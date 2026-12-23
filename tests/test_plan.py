import copy
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unicodedata
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import plan  # noqa: E402

EXAMPLE_PATH = ROOT / "docs/examples/plan.json"
EXAMPLE = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))


def clean():
    """El ejemplo sin nada de lo que avisa: con todo hecho."""
    value = copy.deepcopy(EXAMPLE)
    value["images"]["reloj"]["source"] = "petición 12"
    return value


FILES = ["video/img/editor.webp", "video/img/historial.webp"]


def run(value, files=FILES):
    return plan.check(value, [f for f in files if f.startswith("video/img/")], set(files).__contains__)


class Plan(unittest.TestCase):
    def fails(self, expected, value, files=FILES):
        """Hay un solo fallo, y es ese."""
        found, _ = run(value, files)
        self.assertEqual(len(found), 1, found)
        self.assertIn(expected, found[0])

    def warns(self, expected, value, files=FILES):
        """No hay fallos y hay un solo aviso, ese."""
        found, warnings = run(value, files)
        self.assertEqual(found, [])
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn(expected, warnings[0])

    def changed(self, *path, value=None, drop=False):
        order = clean()
        target = order
        for key in path[:-1]:
            target = target[key]
        if drop:
            del target[path[-1]]
        else:
            target[path[-1]] = value
        return order

    def test_complete_plan_is_silent(self):
        self.assertEqual(run(clean()), ([], []))

    def test_example_only_warns(self):
        found, warnings = plan.check(EXAMPLE)
        self.assertEqual(found, [])
        self.assertEqual(len(warnings), 3, warnings)
        for expected in ("«video/img/editor.webp»", "«video/img/historial.webp»", "`pending`"):
            self.assertTrue(any(expected in w for w in warnings), expected)

    def test_missing_top_fields(self):
        for key in ("promise", "thumbnail", "scenes"):
            for drop in (True, False):
                with self.subTest(key=key, drop=drop):
                    found, _ = run(self.changed(key, value="", drop=drop))
                    self.assertTrue(any(f"Falta `{key}`" in p for p in found), found)
        found, _ = run(self.changed("images", drop=True))
        self.assertIn("Falta `images`: las imágenes, cada una con su id.", found)

    def test_missing_thumbnail_fields(self):
        for drop in (True, False):
            self.fails("Miniatura: falta `text`", self.changed("thumbnail", "text", value=" ", drop=drop))
        order = self.changed("thumbnail", "shows", value=[])
        order["images"].pop("reloj")
        self.fails("Miniatura: `shows` está vacío", order)
        order["thumbnail"].pop("shows")
        self.fails("Miniatura: falta `shows`", order)

    def test_missing_scene_fields(self):
        for key, expected in (("id", "Escena 2: falta `id`"), ("adds", "falta `adds`"), ("from", "falta `from`"),
                              ("to", "falta `to`")):
            with self.subTest(key):
                found, _ = run(self.changed("scenes", 1, key, drop=True))
                self.assertEqual(len(found), 1, found)
                self.assertIn(expected, found[0])
        order = self.changed("scenes", 1, "shows", drop=True)
        order["images"]["historial"].pop("file")
        self.fails("Escena «historial»: falta `shows`", order, FILES[:1])

    def test_missing_image_fields(self):
        for key, expected in (("origin", "falta `origin`"), ("source", "falta `source`")):
            for drop in (True, False):
                with self.subTest(key=key, drop=drop):
                    self.fails(f"Imagen «historial»: {expected}",
                               self.changed("images", "historial", key, value="", drop=drop))
        for key in ("why", "repeat", "file"):
            found, _ = run(self.changed("images", "editor", key, value=""))
            self.assertTrue(any(f"`{key}` está vacío" in p for p in found), found)

    def test_undefined_image(self):
        for where, path in (("Escena «cierre»: ", ("scenes", 2)), ("Miniatura: ", ("thumbnail",))):
            order = clean()
            target = order
            for key in path:
                target = target[key]
            target["shows"] = target["shows"] + ["fantasma"]
            self.fails(f"{where}cita la imagen «fantasma», que no está en `images`", order)

    def test_unknown_origin(self):
        self.fails("origen desconocido «foto»", self.changed("images", "historial", "origin", value="foto"))

    def test_montage_without_why(self):
        for drop in (True, False):
            self.fails("Imagen «atajo»: falta `why`", self.changed("images", "atajo", "why", value="", drop=drop))

    def test_overlapping_scenes(self):
        self.fails("«perdida» y «historial» se pisan", self.changed("scenes", 1, "from", value=5))
        order = clean()
        order["scenes"].reverse()
        self.assertEqual(run(order), ([], []))
        order = self.changed("scenes", 0, "to", value=22)
        found, warnings = run(order)
        self.assertEqual(found, ["Las escenas «perdida» y «historial» se pisan.",
                                 "Las escenas «perdida» y «cierre» se pisan."])
        self.assertEqual(warnings, [])

    def test_repeated_scene_id(self):
        self.fails("el id «perdida» está repetido", self.changed("scenes", 1, "id", value="perdida"))

    def test_bad_times(self):
        self.fails("`from` no puede ser menor que 0", self.changed("scenes", 0, "from", value=-1))
        self.assertIn("`to` tiene que ser mayor que `from`", run(self.changed("scenes", 2, "to", value=16))[0][0])
        for odd in (True, "6", None, [], float("nan"), float("inf")):
            with self.subTest(odd=odd):
                found, _ = run(self.changed("scenes", 2, "to", value=odd))
                self.assertEqual(found, ["Escena «cierre»: falta `to`, en segundos."])
        self.assertEqual(run(self.changed("scenes", 2, "to", value=10 ** 400))[0], [])

    def test_undeclared_file(self):
        self.fails("«video/img/sub/otra.png» no lo declara", clean(), FILES + ["video/img/sub/otra.png"])

    def test_repeated_image_without_repeat(self):
        self.warns("sale en 2 escenas (perdida, cierre) sin `repeat`",
                   self.changed("images", "editor", "repeat", drop=True))
        self.assertEqual(run(self.changed("scenes", 0, "shows", value=["editor", "editor"])), ([], []))

    def test_text_only_scene(self):
        order = self.changed("scenes", 1, "shows", value=[])
        self.warns("Escena «historial»: es solo de texto, sin `why`", order)
        order["scenes"][1]["why"] = "la frase es lo que se enseña"
        _, warnings = run(order)
        self.assertFalse([line for line in warnings if "solo de texto" in line or "`why`" in line], warnings)
        self.fails("Escena «historial»: `why` está vacío", self.changed("scenes", 1, "why", value=" "))

    def test_gap(self):
        self.warns("Hueco sin escena entre «perdida» y «historial»: del segundo 6 al 7",
                   self.changed("scenes", 1, "from", value=7))
        self.assertEqual(run(self.changed("scenes", 0, "from", value=2)), ([], []))

    def test_unused_image(self):
        order = clean()
        order["images"]["sobra"] = {"origin": "capture", "source": "x"}
        self.warns("Imagen «sobra»: no la usa", order)

    def test_pending_source(self):
        self.warns("Imagen «reloj»: `source` está en `pending`",
                   self.changed("images", "reloj", "source", value="pending"))

    def test_file_not_there_yet(self):
        self.warns("el archivo «video/img/historial.webp» aún no existe", clean(), FILES[:1])

    def test_unknown_keys(self):
        for path, where in ((("publico",), ""), (("thumbnail", "texto"), "Miniatura: "),
                            (("scenes", 0, "show"), "Escena «perdida»: "),
                            (("images", "reloj", "files"), "Imagen «reloj»: ")):
            with self.subTest(path):
                self.warns(f"{where}`{path[-1]}` no está en el formato", self.changed(*path, value="x"))

    def test_paths_are_normalized(self):
        for written in ("./video/img/historial.webp", "video\\img\\historial.webp", "video//x/../img/historial.webp"):
            with self.subTest(written):
                self.assertEqual(run(self.changed("images", "historial", "file", value=written)), ([], []))

    def test_paths_out_of_the_piece(self):
        for written in ("/tmp/a.png", "C:\\a.png", "C:a.png", "\\\\server\\a.png", "../a.png", "../otra/a.png",
                        "../../01-x/a.png", "../01-x/../../a.png", "../01-x", ".", ".."):
            with self.subTest(written):
                found, _ = run(self.changed("images", "historial", "file", value=written), FILES[:1])
                self.assertEqual(len(found), 1, found)
                self.assertIn("`file` tiene que ser una ruta dentro de la pieza", found[0])

    def test_sibling_piece_is_allowed(self):
        shared = "../01-editor-es/video/img/historial.webp"
        order = self.changed("images", "historial", "file", value=shared)
        self.assertEqual(run(order, FILES[:1] + [shared]), ([], []))

    def test_plan_that_is_not_an_object(self):
        for odd in ([], 3, "x", None, True):
            self.assertEqual(plan.check(odd), (["El plan tiene que ser un objeto JSON."], []))
        found, _ = plan.check({})
        self.assertEqual([p.split(":")[0] for p in found],
                         ["Falta `promise`", "Falta `thumbnail`", "Falta `scenes`", "Falta `images`"])

    def test_odd_values_are_reported_not_raised(self):
        valid = [("text", "x"), ("id", "x"), ("adds", "x"), ("from", 3), ("source", "x"), ("why", "x"), ("repeat", "x"),
                 ("shows", [])]
        for odd in ([], {}, 3, "x", True, None, [1], [["x"]], [{}]):
            for key in EXAMPLE:
                with self.subTest(key=key, odd=odd):
                    self.assertTrue(run(self.changed(key, value=odd))[0] or key == "promise" and odd == "x")
            for path in (("thumbnail", "text"), ("scenes", 0), ("scenes", 0, "id"),
                         ("scenes", 0, "adds"), ("scenes", 0, "from"), ("scenes", 0, "shows"), ("images", "editor"),
                         ("images", "editor", "origin"), ("images", "editor", "source"), ("images", "editor", "file"),
                         ("images", "editor", "why"), ("images", "editor", "repeat")):
                with self.subTest(path=path, odd=odd):
                    found, _ = run(self.changed(*path, value=odd))
                    self.assertEqual(not found, (path[-1], odd) in valid, found)
        self.fails("Escena «perdida»: falta `shows`",
                   self.changed("scenes", 0, "shows", value="editor"))
        self.fails("`shows` solo lleva ids", self.changed("scenes", 0, "shows", value=["editor", 3]))
        self.assertIn("Imagen «editor»: tiene que ser un objeto.", run(self.changed("images", "editor", value="x"))[0])
        self.assertIn("Escena 1: tiene que ser un objeto.", run(self.changed("scenes", 0, value="x"))[0])


class Command(unittest.TestCase):
    def run_it(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/plan.py"), *map(str, args)],
                              capture_output=True, encoding="utf-8", cwd=cwd,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def test_example(self):
        done = self.run_it(EXAMPLE_PATH)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertTrue(done.stdout.startswith("plan OK\n\nAvisos, no impiden seguir:\n"), done.stdout)
        self.assertEqual(done.stdout.count("\n- "), 3, done.stdout)

    def test_piece_folder_and_its_images(self):
        with tempfile.TemporaryDirectory() as folder:
            piece = pathlib.Path(folder) / "02-editor"
            images = piece / "video/img"
            (images / "sub").mkdir(parents=True)
            (images / ".cache").mkdir()
            for name in ("editor.webp", "historial.webp", ".DS_Store", ".cache/x.png"):
                (images / name).write_bytes(b"x")
            (piece / "plan.json").write_text("\ufeff" + json.dumps(clean()), encoding="utf-8")
            for args, cwd in (((piece,), None), (("plan.json",), piece), ((".",), piece)):
                done = self.run_it(*args, cwd=cwd)
                self.assertEqual((done.returncode, done.stdout), (0, "plan OK\n"), done.stderr)
            (images / "sub/sobra.png").write_bytes(b"x")
            done = self.run_it(piece)
            self.assertEqual(done.returncode, 1)
            self.assertEqual(done.stdout, "Hay que arreglar:\n"
                             "1. «video/img/sub/sobra.png» no lo declara ninguna imagen del plan.\n")

    def test_accents_in_either_form(self):
        plan = clean()
        plan["images"]["historial"]["file"] = "video/img/canción.webp"
        for form in ("NFC", "NFD"):
            with self.subTest(form=form), tempfile.TemporaryDirectory() as folder:
                images = pathlib.Path(folder) / "video/img"
                images.mkdir(parents=True)
                for name in ("editor.webp", unicodedata.normalize(form, "canción.webp")):
                    (images / name).write_bytes(b"x")
                (pathlib.Path(folder) / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
                done = self.run_it(folder)
                self.assertEqual((done.returncode, done.stdout), (0, "plan OK\n"), done.stderr)

    def test_unreadable_and_wrong_use(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = pathlib.Path(folder) / "plan.json"
            for args, expected in (((), "python3 scripts/plan.py <pieza>"), (("a", "b"), "<pieza>"),
                                   ((ROOT / "README.md",), "README.md» no es una carpeta"), (("no-existe",), "«no-existe» no es"), ((folder,), "no se puede leer"),
                                   ((bad.with_name("no.json"),), "no se puede leer")):
                with self.subTest(args=args):
                    done = self.run_it(*args)
                    self.assertEqual(done.returncode, 2)
                    self.assertIn(expected, done.stderr)
                    self.assertNotIn("Traceback", done.stderr)
            for content in (b"{", b"\xff\xfe\x00", b"[" * 100000):
                bad.write_bytes(content)
                done = self.run_it(bad)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertIn("plan: no se puede leer", done.stderr)
                self.assertNotIn("Traceback", done.stderr)
            bad.write_text("[]", encoding="utf-8")
            done = self.run_it(bad)
            self.assertEqual(done.returncode, 1)
            self.assertIn("El plan tiene que ser un objeto JSON.", done.stdout)
            bad.write_text('{"\\ud800": 1}', encoding="utf-8")
            done = self.run_it(bad)
            self.assertEqual((done.returncode, done.stderr), (1, ""))


if __name__ == "__main__":
    unittest.main()
