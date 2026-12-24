"""Las imágenes: la petición y el montaje de lo entregado.

Casos límite del plan: con fallos, ilegible, con un campo repetido; nada pendiente; solo `first`, o ninguna; dos `file`
iguales; `file` en una carpeta que no existe, o en otra pieza.
De la orden: P-id mal escrito o que es el principio de otro; opciones desconocidas; pieza o carpeta que no existe.
De la entrega: parcial, vacía, dos archivos para una imagen, ocultos, extensión en mayúsculas, nombre con espacios en la
ruta; un archivo que no es una imagen o está cortado; otra proporción; menor; zona no lisa o de otro color; texto `gimg`
ausente, roto, comprimido o con tipos raros.
De la salida: sin metadatos, del mismo tamaño, sin pérdidas en las capturas; no pisa sin `--rehacer`; todo o nada.
"""

import contextlib
import copy
import functools
import hashlib
import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]
import imagenes  # noqa: E402
import media_tools  # noqa: E402

MISSING = "" if shutil.which("ffmpeg") else "no hay ffmpeg"
GIMG = {"prompt": "un encargo privado", "seed": 42, "model": "modelo-x", "width": 64, "height": 36}


@functools.cache
def picture(width=64, height=36, color="fbfcfd", box=""):
    """Un PNG liso y, si se pide, con una caja negra."""
    draw = f",drawbox={box}:color=black:t=fill" if box else ""
    return subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x{color}:s={width}x{height},format=rgb24"
                           f"{draw}", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                          capture_output=True, check=True).stdout


def chunk(data, kind, body):
    """El PNG con un trozo más, tras la cabecera."""
    piece = struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return data[:33] + piece + data[33:]


def plan():
    def image(origin="gvig", name="a", **ask):
        return {"origin": origin, "source": "pending", "file": f"video/img/{name}.webp",
                "ask": {"what": f"la imagen {name}", "size": "64x36", **ask}}

    return {"promise": "Se sabe  regar", "look": ["una tinta", "sin texto"],
            "thumbnail": {"text": "RIEGA", "shows": ["a"]},
            "scenes": [{"id": "una", "from": 0, "to": 5, "adds": "x", "shows": ["a", "b", "pantalla"]}],
            "images": {"a": image(), "b": image(name="b", first=True,
                                                flat=[{"box": [0, 0, 0.5, 1], "color": "#fbfcfd"}]),
                       "pantalla": image("capture", "pantalla")}}


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.piece, self.delivery = self.root / "01-una pieza", self.root / "entrega"
        (self.piece / "video").mkdir(parents=True)
        self.delivery.mkdir()
        self.plan = plan()
        self.save()

    def save(self):
        (self.piece / "plan.json").write_text(json.dumps(self.plan), encoding="utf-8")

    def asked(self, request_id="P-abc12"):
        for image in self.plan["images"].values():
            image["source"] = request_id
        self.save()

    def give(self, name, data=None):
        (self.delivery / name).write_bytes(picture() if data is None else data)

    def run_it(self, *args):
        out, err = io.StringIO(), io.StringIO()
        for stream in (out, err):
            stream.reconfigure = lambda **_: None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = imagenes.main(["imagenes", *map(str, args)])
        return code, out.getvalue(), err.getvalue()

    def mount(self, *extra):
        return self.run_it("monta", self.piece, "P-abc12", self.delivery, *extra)

    def written(self):
        return sorted(path.name for path in (self.piece / "video").rglob("*") if path.is_file())


class Request(Folder):
    def test_body(self):
        code, out, err = self.run_it("pide", self.piece)
        self.assertEqual(code, 0, err)
        for expected in ("Al acabar el vídeo: Se sabe regar", "- una tinta\n- sin texto", "Primero `b`", "parad ahí",
                         "### b (64x36)", "del 0 al 50 % y de arriba abajo del 0 al 100 %, en `#fbfcfd`",
                         "`<id>.png`", "semilla", "repo público"):
            self.assertIn(expected, out)
        self.assertLess(out.index("### b "), out.index("### a "))
        self.assertIn("aviso: ", err)  # los `file` aún no existen: se pide igual
        self.assertNotIn("aviso", out)

    def test_no_order_without_first_and_others(self):
        for first in (False, True):
            for image in self.plan["images"].values():
                image["ask"]["first"] = first
            self.save()
            self.assertNotIn("## Orden", self.run_it("pide", self.piece)[1])

    def test_pieces(self):
        code, out, err = self.run_it("pide", self.piece / "plan.json", "--piezas")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)[0], {"key": "b", "description": "la imagen b", "format": "png", "width": 64,
                                              "height": 36})
        self.assertEqual([one["key"] for one in json.loads(out)], ["b", "a", "pantalla"])

    def test_nothing_pending(self):
        self.asked()
        code, out, err = self.run_it("pide", self.piece)
        self.assertEqual((code, out), (1, ""))
        self.assertIn("No hay nada que pedir", err)

    def test_bad_plan_asks_nothing(self):
        del self.plan["images"]["a"]["ask"]["size"]
        self.save()
        code, out, err = self.run_it("pide", self.piece)
        self.assertEqual((code, out), (1, ""))
        self.assertIn("falta `ask.size`", err)

    def test_unreadable_or_repeated(self):
        for content, code, expected in (("{", 2, "no es JSON"), ('{"a": 1, "a": 2}', 1, "«a» está repetido")):
            (self.piece / "plan.json").write_text(content, encoding="utf-8")
            done = self.run_it("pide", self.piece)
            self.assertEqual(done[0], code, done[2])
            self.assertIn(expected, done[2])
        done = self.run_it("pide", self.root / "no-hay")
        self.assertEqual(done[0], 2)
        self.assertIn("no se puede leer", done[2])

    def test_wrong_use(self):
        for args in ((), ("pide",), ("pide", "a", "--otra"), ("pide", "a", "b"), ("monta", "a", "P-1"),
                     ("monta", "a", "abc", "b"), ("monta", "a", "P-1", "b", "--piezas")):
            with self.subTest(args=args):
                code, _, err = self.run_it(*args)
                self.assertEqual(code, 2)
                self.assertIn("python3 scripts/imagenes.py pide", err)


def jpeg(width=64, height=36, color="fbfcfd", orientation=0, noise=False):
    """Un JPG; con `orientation`, además, un EXIF con ella y un autor."""
    source = f"testsrc2=s={width}x{height}" if noise else f"color=c=0x{color}:s={width}x{height}"
    data = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, "-frames:v", "1", "-f", "image2pipe",
                           "-c:v", "mjpeg", "-"], capture_output=True, check=True).stdout
    if not orientation:
        return data
    return data[:2] + segment(0xe1, b"Exif\0\0" + exif(orientation)) + data[2:]


def exif(orientation):
    author = b"PRIVADO-AUTOR\0"
    return (b"MM\0*" + struct.pack(">IH", 8, 2) + struct.pack(">HHIHH", 0x112, 3, 1, orientation, 0)
            + struct.pack(">HHII", 0x13b, 2, len(author), 38) + bytes(4) + author)


def segment(marker, body):
    return bytes([0xff, marker]) + struct.pack(">H", len(body) + 2) + body


def icc(name):
    """Lo justo de un perfil ICC: su tabla con la etiqueta `desc`."""
    desc = b"desc" + bytes(4) + struct.pack(">I", len(name) + 1) + name.encode() + b"\0"
    return bytes(128) + struct.pack(">I4sII", 1, b"desc", 144, len(desc)) + desc


@media_tools.requires(MISSING)
class Mount(Folder):
    def setUp(self):
        super().setUp()
        self.asked()

    def all_three(self):
        for name in ("a", "b", "pantalla"):
            self.give(f"{name}.png")

    def test_mounts_all_and_prints_the_table(self):
        secret = chunk(picture(), b"tEXt", b"gimg\0" + json.dumps(GIMG).encode())
        self.all_three()
        self.give("a.png", secret)
        self.give(".b.png", b"oculto")
        code, out, err = self.mount()
        self.assertEqual(code, 0, err)
        self.assertEqual(self.written(), ["a.webp", "b.webp", "pantalla.webp"])
        digest = hashlib.sha256(secret).hexdigest()[:12]
        self.assertIn(f"| a | P-abc12 | `video/img/a.webp` | 64x36 | modelo-x | 42 | `{digest}` |", out)
        self.assertIn("| no consta | no consta |", out)
        self.assertNotIn("Avisos", out)
        self.assertIn("tamaño final", out)
        result = (self.piece / "video/img/a.webp").read_bytes()
        self.assertEqual(result[8:12], b"WEBP")
        self.assertNotIn(b"encargo privado", result)
        self.assertIn(b"VP8 ", result)  # la ilustración, con pérdidas
        self.assertIn(b"VP8L", (self.piece / "video/img/pantalla.webp").read_bytes())  # la captura, sin ellas

    def test_png_output_has_no_text(self):
        self.plan["images"]["a"]["file"] = "video/img/a.png"
        self.save()
        self.give("a.PNG", chunk(picture(), b"tEXt", b"gimg\0" + json.dumps(GIMG).encode()))
        code, _, err = self.mount()
        self.assertEqual(code, 0, err)
        result = (self.piece / "video/img/a.png").read_bytes()
        self.assertNotIn(b"encargo privado", result)
        self.assertNotIn(b"gimg", result)
        self.assertEqual(struct.unpack(">II", result[16:24]), (64, 36))

    def test_partial_delivery(self):
        self.give("a.png")
        code, out, err = self.mount()
        self.assertEqual(code, 0, err)
        self.assertIn("Faltan en la entrega: b, pantalla.", out)
        self.assertEqual(self.written(), ["a.webp"])

    def test_empty_delivery_or_other_request(self):
        code, _, err = self.mount()
        self.assertEqual(code, 1)
        self.assertIn("no está ninguna de las pedidas: a.png", err)
        self.asked("P-abc123 (toma 2)")
        self.all_three()
        code, _, err = self.mount()
        self.assertEqual(code, 1)
        self.assertIn("Ninguna imagen del plan", err)
        self.asked("P-abc12, toma 2")
        self.assertEqual(self.mount()[0], 0)

    def test_no_folder(self):
        code, _, err = self.run_it("monta", self.piece, "P-abc12", self.root / "no-hay")
        self.assertEqual(code, 2)
        self.assertIn("no se puede leer la carpeta", err)

    def fails(self, expected, *extra):
        before = self.written()
        code, out, err = self.mount(*extra)
        self.assertEqual((code, out), (1, ""), err)
        self.assertIn(expected, err)
        self.assertEqual(self.written(), before)

    def test_two_files_for_one_image(self):
        self.all_three()
        self.give("a.jpg")
        self.fails("más de un archivo para «a»: a.jpg, a.png")

    def test_broken_image_writes_nothing(self):
        for data in (b"no es una imagen", picture()[:60]):
            with self.subTest(data=data[:8]):
                self.all_three()
                self.give("b.png", data)
                self.fails("b.png no se puede leer como imagen")

    def test_other_proportion(self):
        self.all_three()
        self.give("b.png", picture(64, 40))
        self.fails("mide 64x40 y se pidió 64x36: la proporción")

    def test_smaller_warns(self):
        self.give("a.png", picture(32, 18))
        code, out, err = self.mount()
        self.assertEqual(code, 0, err)
        self.assertIn("«a»: mide 32x18, menos que los 64x36 pedidos (50 % menos de ancho)", out)

    def test_flat_zone(self):
        for data, expected in ((picture(box="x=8:y=9:w=8:h=9"), "no es lisa: el 6,2 % se aparta hasta 253 niveles de "
                                "255, entre el 12,5 y el 25 % de ancho y el 25 y el 50 % de alto"),
                               (picture(color="13212b"), "no es de su color: lo que más se ve es #13212b"),
                               (picture(color="f6f7f8"), None),  # dentro del margen
                               (picture(box="x=40:y=0:w=20:h=36"), None)):  # fuera de la zona
            with self.subTest(expected=expected):
                self.give("b.png", data)
                code, out, err = self.mount("--rehacer")
                self.assertEqual(code, 0, err)
                if expected:
                    self.assertIn(expected, out)
                else:
                    self.assertNotIn("Avisos", out)

    def test_does_not_overwrite_without_rehacer(self):
        self.all_three()
        (self.piece / "video/img").mkdir()
        (self.piece / "video/img/b.webp").write_bytes(b"antes")
        self.fails("ya existe: con --rehacer")
        self.assertEqual((self.piece / "video/img/b.webp").read_bytes(), b"antes")
        self.assertEqual(self.mount("--rehacer")[0], 0)
        self.assertNotEqual((self.piece / "video/img/b.webp").read_bytes(), b"antes")

    def test_new_folders_are_removed_if_nothing_is_written(self):
        self.all_three()
        self.plan["images"]["b"]["file"] = "video/img/sub/b.webp"
        self.save()
        (self.piece / "video/img").mkdir()
        (self.piece / "video/img/a.webp").write_bytes(b"antes")
        self.fails("ya existe")
        self.assertFalse((self.piece / "video/img/sub").exists())

    def test_two_images_one_file(self):
        self.plan["images"]["b"]["file"] = "./video/img/a.webp"
        self.save()
        self.all_three()
        self.fails("«a» y «b» van al mismo archivo")

    def test_exif_does_not_reach_the_output(self):
        self.plan["images"]["a"]["file"] = "video/img/a.png"
        self.save()
        for name, data in (("a.png", chunk(picture(), b"eXIf", exif(1))), ("a.jpg", jpeg(orientation=1))):
            for target in ("a.png", "a.webp"):
                with self.subTest(name=name, target=target):
                    self.plan["images"]["a"]["file"] = f"video/img/{target}"
                    self.save()
                    self.give(name, data)
                    code, _, err = self.mount("--rehacer")
                    self.assertEqual(code, 0, err)
                    result = (self.piece / "video/img" / target).read_bytes()
                    for private in (b"PRIVADO-AUTOR", b"eXIf", b"EXIF"):
                        self.assertNotIn(private, result)
                    (self.piece / "video/img" / target).unlink()  # si no, el plan siguiente no la declara
                    (self.delivery / name).unlink()

    def test_the_file_of_another_image_is_not_overwritten(self):
        self.plan["images"]["real"] = {"origin": "capture", "source": "la pantalla", "file": "./video/img/a.webp"}
        self.save()
        (self.piece / "video/img").mkdir()
        (self.piece / "video/img/a.webp").write_bytes(b"la captura")
        self.all_three()
        self.fails("«a» y «real» van al mismo archivo", "--rehacer")
        self.assertEqual((self.piece / "video/img/a.webp").read_bytes(), b"la captura")

    def test_exif_rotation_both_ways(self):
        for orientation in (6, 8):
            with self.subTest(orientation=orientation):
                self.give("a.jpg", jpeg(36, 64, orientation=orientation))  # se ve 64x36
                code, out, err = self.mount("--rehacer")
                self.assertEqual(code, 0, err)
                self.assertIn("| 64x36 |", out)
                self.assertNotIn("Avisos", out)
                self.give("a.jpg", jpeg(64, 36, orientation=orientation))  # se ve 36x64
                code, _, err = self.mount("--rehacer")
                self.assertEqual(code, 1)
                self.assertIn("mide 36x64 y se pidió 64x36", err)

    def test_cut_jpeg(self):
        whole = jpeg(noise=True)
        thumbnail = segment(0xe1, jpeg())  # su fin de imagen no vale por el de la grande
        for data in (whole, whole[:2] + thumbnail + whole[2:]):
            for share in (0.3, 0.6, 0.9):
                with self.subTest(share=share, size=len(data)):
                    self.give("a.jpg", data[:len(data) - round(len(whole) * (1 - share))])
                    self.fails("a.jpg no se puede leer como imagen")
        self.give("a.jpg", whole + b"algo detras")
        code, _, err = self.mount()
        self.assertEqual(code, 0, err)

    def test_flat_zone_only_counts_whole_pixels(self):
        zone = self.plan["images"]["b"]["ask"]["flat"][0]
        for box, draw in (([0.6, 0, 1, 1], "x=0:y=0:w=39:h=36"), ([0, 0.6, 1, 1], "x=0:y=0:w=64:h=22"),
                          ([0, 0, 0.4, 1], "x=25:y=0:w=39:h=36"), ([0.501, 0, 0.502, 1], "x=0:y=0:w=32:h=36"),
                          ([0.999, 0.999, 1, 1], "x=0:y=0:w=63:h=36")):
            with self.subTest(box=box):
                zone["box"] = box
                self.save()
                self.give("b.png", picture(box=draw))
                code, out, err = self.mount("--rehacer")
                self.assertEqual(code, 0, err)
                self.assertNotIn("Avisos", out)

    def test_file_of_another_piece(self):
        self.plan["images"]["a"]["file"] = "../02-en/video/img/a.webp"
        self.save()
        self.all_three()
        self.fails("«a»: su `file` es de otra pieza que no existe")
        self.assertFalse((self.root / "02-en").exists())
        (self.root / "02-en").mkdir()
        code, _, err = self.mount()
        self.assertEqual(code, 0, err)
        self.assertTrue((self.root / "02-en/video/img/a.webp").is_file())

    def test_color_profile(self):
        def png(name):
            return chunk(picture(), b"iCCP", b"icc\0\0" + zlib.compress(icc(name)))

        def jpg(name):
            return jpeg()[:2] + segment(0xe2, b"ICC_PROFILE\0\1\1" + icc(name)) + jpeg()[2:]

        for make, file in ((png, "a.png"), (jpg, "a.jpg")):
            for name, warns in (("Display P3", True), ("sRGB IEC61966-2.1", False)):
                with self.subTest(file=file, name=name):
                    self.give(file, make(name))
                    code, out, err = self.mount("--rehacer")
                    self.assertEqual(code, 0, err)
                    self.assertEqual("perfil de color que no es sRGB (Display P3)" in out, warns, out)
                    self.assertNotIn(b"ICCP", (self.piece / "video/img/a.webp").read_bytes())
            (self.delivery / file).unlink()

    def test_output_that_is_an_input(self):
        self.plan["images"]["a"]["file"] = "video/img/a.png"
        self.save()
        (self.piece / "video/img").mkdir()
        (self.piece / "video/img/a.png").write_bytes(picture())
        self.delivery = self.piece / "video/img"
        self.fails("es una de las entradas", "--rehacer")


class Recipe(unittest.TestCase):
    def test_webp_profile_and_cicp(self):
        profile = icc("Display P3")
        webp = b"RIFF" + bytes(4) + b"WEBP" + b"ICCP" + struct.pack("<I", len(profile)) + profile
        self.assertEqual(imagenes.foreign_colors(webp), "Display P3")
        head = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4s", 13, b"IHDR") + bytes(17)
        self.assertEqual(imagenes.foreign_colors(chunk(head, b"cICP", bytes([12, 13, 0, 1]))), "cICP 12/13")
        self.assertIsNone(imagenes.foreign_colors(chunk(head, b"cICP", bytes([1, 13, 0, 1]))))
        self.assertEqual(imagenes.foreign_colors(chunk(head, b"iCCP", b"x\0\0roto")), "sin nombre")

    def test_text_chunks(self):
        head = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4s", 13, b"IHDR") + bytes(17)
        body = json.dumps(GIMG).encode()
        for kind, data in ((b"zTXt", b"gimg\0\0" + zlib.compress(body)), (b"iTXt", b"gimg\0\0\0es\0\0" + body),
                           (b"iTXt", b"gimg\0\1\0\0\0" + zlib.compress(body))):
            self.assertEqual(imagenes.recipe(chunk(head, kind, data)), ("modelo-x", "42"))
        for data in (b"gimg\0{", b"gimg\0[1]", b"gimg\0" + json.dumps({"model": [1], "seed": True}).encode(),
                     b"otro\0" + body):
            self.assertEqual(imagenes.recipe(chunk(head, b"tEXt", data)), ("no consta", "no consta"))
        self.assertEqual(imagenes.recipe(chunk(head, b"tEXt", b'gimg\0{"model": "a|b\\nc", "seed": 0}')),
                         ("a\\|b c", "0"))
        for odd in (b"", b"RIFF", head[:10]):
            self.assertEqual(imagenes.recipe(odd), ("no consta", "no consta"))


if __name__ == "__main__":
    unittest.main()
