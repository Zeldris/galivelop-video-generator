"""La entrada y el cierre del faro sobre un vídeo ya hecho (`content/marca/faro`, GVV-29): montaje y rechazos."""

import array
import json
import math
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from media_tools import requires
from test_cartela import MISSING, NO_TOOLS, NODE, PLAYWRIGHT

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "content" / "marca" / "faro" / "faro.mjs"
TONE = "sine=frequency=440:sample_rate=48000"
SRT = "1\n00:00:00,100 --> 00:00:01,000\nHola\n"
HIGH = "sine=frequency=5000:sample_rate=48000"  # un tono que ni el arpa ni el mar llevan
TAGS = ("color_space", "color_range", "color_primaries", "color_transfer")
BT709 = {"color_space": "bt709", "color_range": "tv"}  # como las piezas de la skill


def run(*args, **kwargs):
    return subprocess.run(args, capture_output=True, check=True, timeout=120, **kwargs)


class Bench:
    """Las ayudas de las clases de abajo. Van separadas porque las pruebas se reparten por clases y cada montaje es lento."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.piece = self.tmp / "piece"
        (self.piece / "media").mkdir(parents=True)
        self.work = self.tmp / "work"
        self.work.mkdir()
        self.out = self.tmp / "salida.mp4"

    def video(self, size="1920x1080", fps=30, frames=40, sound=TONE, tags=None):
        """Rojo, con el fotograma 0 (la portada) azul. `tags`: sus etiquetas de color; sin ellas, ninguna."""
        tags = tags or {}
        values = [tags.get(key, "unknown") for key in TAGS]
        params = "setparams=colorspace={}:range={}:color_primaries={}:color_trc={}".format(*values)
        options = [x for key, value in tags.items()
                   for x in ("-" + {"color_space": "colorspace", "color_transfer": "color_trc"}.get(key, key), value)]
        audio = ["-f", "lavfi", "-i", sound] if sound else []
        run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=red:s={size}:r={fps}", *audio,
            "-vf", f"drawbox=color=blue:t=fill:enable='eq(n,0)',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{params}",
            *options, "-frames:v", str(frames), "-t", str(frames / fps),
            "-c:v", "libx264", "-preset", "ultrafast", str(self.piece / "media" / "video.mp4"))
        got = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=" + ",".join(TAGS),
                             "-of", "json", str(self.piece / "media" / "video.mp4")).stdout)["streams"][0]
        self.assertEqual({k: v for k, v in got.items() if v != "unknown"}, tags)

    def remux(self, *before, maps=("0:v", "0:a"), inputs=1):
        """Rehace el video.mp4 sin recodificar. `before`: opciones de la primera entrada."""
        video = self.piece / "media" / "video.mp4"
        old = video.rename(self.tmp / "antes.mp4")
        args = [*before, "-i", str(old), *(["-i", str(old)] if inputs == 2 else [])]
        run("ffmpeg", "-loglevel", "error", *args, *[x for m in maps for x in ("-map", m)], "-c", "copy", str(video))
        old.unlink()

    def samples(self, file, rate):
        raw = run("ffmpeg", "-loglevel", "error", "-i", str(file), "-map", "0:a", "-ac", "1", "-ar", str(rate),
                  "-f", "s16le", "-").stdout
        return array.array("h", raw)

    def run_faro(self, *extra, color="#00FF00", lang="es", out=None, **env):
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, "TMPDIR": str(self.work), **env}
        return subprocess.run([NODE, str(SCRIPT), str(self.piece), str(out or self.out), color, lang, *map(str, extra)],
                              capture_output=True, text=True, timeout=600, cwd=self.tmp, env=env)

    def fails(self, needle, *extra, **args):
        done = self.run_faro(*extra, **args)
        self.assertIn(needle, done.stderr)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(list(self.work.glob("faro-*")), [])

    def rejects(self, needle, *extra, **args):
        self.fails(needle, *extra, **args)
        self.assertFalse(Path(args.get("out") or self.out).exists())

    def pixels(self, frame):
        """El fotograma, reducido a 192x108 en RGB."""
        raw = run("ffmpeg", "-loglevel", "error", "-i", str(self.out), "-vf",
                  f"select=eq(n\\,{frame}),scale=192:108:in_color_matrix=bt709:flags=neighbor", "-frames:v", "1",
                  "-pix_fmt", "rgb24", "-f", "rawvideo", "-").stdout
        self.assertEqual(len(raw), 192 * 108 * 3)
        return [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]

    def assert_colour(self, frame, yuv):
        """El centro del fotograma en YUV, tal como se guarda: la vuelta a RGB redondea distinto según ffmpeg."""
        raw = run("ffmpeg", "-loglevel", "error", "-i", str(self.out), "-vf", f"select=eq(n\\,{frame}),crop=2:2:960:540",
                  "-frames:v", "1", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-").stdout
        for got, want in zip((raw[0], raw[4], raw[5]), yuv):
            self.assertAlmostEqual(got, want, delta=1, msg=f"fotograma {frame}")

    def assert_colours(self):
        """El rojo de la pieza no se mueve y el cierre acaba en el oscuro de la marca, #0d171e."""
        self.assert_colour(96, (63, 102, 240))
        self.assert_colour(315, (34, 132, 123))


@requires(NO_TOOLS)
class Faro(Bench, unittest.TestCase):
    def test_a_piece_tagged_otherwise(self):
        for tags in ({**BT709, "color_space": "smpte170m"}, {**BT709, "color_range": "pc"}):
            with self.subTest(tags):
                self.video(tags=tags)
                self.rejects("está etiquetado en otro color")
                (self.piece / "media" / "video.mp4").unlink()

    def test_bad_arguments(self):
        for args in ({"color": "violeta"}, {"lang": "fr"}, {"out": self.tmp / "salida.mov"}):
            with self.subTest(args):
                self.rejects("uso: node faro.mjs", **args)

    def test_an_existing_output_is_left_as_it_was(self):
        self.out.write_bytes(b"mio")
        self.fails("ya existe; usa otro nombre")
        self.assertEqual(self.out.read_bytes(), b"mio")

    def test_an_output_folder_that_does_not_exist(self):
        self.rejects("la carpeta de salida no existe", out=self.tmp / "no" / "salida.mp4")

    def test_a_piece_without_video(self):
        self.rejects("la pieza no tiene media/video.mp4")

    def test_another_size(self):
        self.video(size="1280x720")
        self.rejects("mide 1280x720 y el faro solo se dibuja sobre 1920x1080")

    def test_another_frame_rate(self):
        self.video(fps=25)
        self.rejects("va a 25/1 imágenes por segundo")

    def test_too_few_frames(self):
        self.video(frames=1)
        self.rejects("es demasiado corto")

    def test_a_video_without_sound(self):
        self.video(sound=None)
        self.rejects("no tiene sonido")

    def test_a_silent_video(self):
        self.video(sound="anullsrc=r=48000:cl=stereo")
        self.rejects("está en silencio")

    def test_subtitles_that_do_not_exist(self):
        self.rejects("no existen los subtítulos", self.tmp / "no.srt")

    def test_existing_subtitles_are_left_as_they_were(self):
        srt = self.tmp / "piece.srt"
        srt.write_text(SRT, encoding="utf-8")
        (self.tmp / "salida.srt").write_text("mio", encoding="utf-8")
        self.rejects("salida.srt ya existe", srt)
        self.assertEqual((self.tmp / "salida.srt").read_text(encoding="utf-8"), "mio")

    def test_unreadable_subtitles(self):
        """Se rechazan antes de abrir el navegador: con uno que no arranca, el que se cuele falla enseguida."""
        self.video()
        stub = self.tmp / "pega" / "node_modules" / "playwright"
        stub.mkdir(parents=True)
        (stub / "index.js").write_text("module.exports = { chromium: { launch() { throw new Error('se ha colado'); } } };\n", encoding="utf-8")
        srt = self.tmp / "piece.srt"
        srt.write_text("no son subtítulos\n", encoding="utf-8")
        bad = {
            "no tiene ningún subtítulo": [b"no son subt\xc3\xadtulos\n", b""],
            "no está en UTF-8": [SRT.replace("Hola", "¡Cámara!").encode("latin-1")],
            "no se pueden leer los subtítulos": [b"hola\n00:00:00,100 --> 00:00:01,000\nx\n"],
            "solo se leen 1": [b"1\n00:00:00,100 --> 00:00:01,000\n\n2\n00:00:01,100 --> 00:00:02,000\nb\n"],
            "mal escritos los tiempos": [SRT.encode() + f"\n9\n{times}\nb\n\n10\n00:00:05,000 --> 00:00:06,000\nc\n".encode() for times in (
                "00:00:03 --> 00:00:04", "00:03,100 --> 00:03,900", "00:00:03:100 --> 00:00:03:900", "00:00:03,100 -> 00:00:03,900",
                "00:00:03,100 --> 00:00:04", "00:00:03,100 –> 00:00:03,900", "00:03 --> 00:04")],
            "se ha colado": [SRT.replace("Hola", text).encode() for text in ("0.1.0 -> 0.2.0", "10:30 -> 11:00", "a --> b")],  # valen
        }
        for reason, contents in bad.items():
            for content in contents:
                with self.subTest(content):
                    srt.write_bytes(content)
                    self.rejects(reason, srt, GW_PLAYWRIGHT_DIR=str(self.tmp / "pega"))
                    self.assertFalse((self.tmp / "salida.srt").exists())

    def test_a_broken_video(self):
        (self.piece / "media" / "video.mp4").write_bytes(b"roto")
        self.rejects("no se puede leer")

    def test_a_missing_program_is_not_a_broken_video(self):
        self.video()
        for there, gone in (("ffmpeg", "ffprobe"), ("ffprobe", "ffmpeg")):
            with self.subTest(gone):
                only = self.tmp / f"sin-{gone}"
                only.mkdir()
                (only / there).symlink_to(shutil.which(there))
                self.rejects(f"falta {gone}: instala ffmpeg", PATH=str(only))

    def test_a_rotated_video(self):
        self.video()
        self.remux("-display_rotation", "90")
        self.rejects("tiene un giro de 90")

    def test_a_picture_that_starts_late(self):
        self.video()
        self.remux("-itsoffset", "0.4", maps=("0:v", "1:a"), inputs=2)
        self.rejects("no empieza en el segundo 0")

    @requires(MISSING)
    def test_the_closing_link_in_each_language(self):
        js = ("const {createRequire}=require('module');const {pathToFileURL}=require('url');"
              "const {chromium}=createRequire(process.argv[1]+'/x.js')('playwright');"
              "(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              "await p.goto(pathToFileURL(process.argv[2]).href);const out={};"
              "for(const l of ['es','en'])out[l]=await p.evaluate((l)=>{window.setup('#00FF00',l);"
              "return document.getElementById('url').textContent},l);"
              "console.log(JSON.stringify(out));await b.close()})()")
        done = run(NODE, "-e", js, PLAYWRIGHT, str(SCRIPT.parent / "faro.html"))
        self.assertEqual(json.loads(done.stdout), {"es": "galivelop.com/es/taller", "en": "galivelop.com/workshop"})

    def test_without_playwright(self):
        self.video()
        self.rejects("GW_PLAYWRIGHT_DIR", GW_PLAYWRIGHT_DIR=str(self.work))


@requires(NO_TOOLS)
class FaroMount(Bench, unittest.TestCase):
    @requires(MISSING)
    def test_the_whole_mount(self):
        self.video()
        srt = self.tmp / "piece.srt"
        srt.write_text(SRT, encoding="utf-8")
        done = self.run_faro(srt)
        self.assertEqual(done.returncode, 0, done.stderr)
        info = json.loads(run("ffprobe", "-v", "error", "-count_packets", "-show_entries",
                              "stream=codec_type,nb_read_packets,width,height,color_space", "-of", "json",
                              str(self.out)).stdout)
        picture, sound = info["streams"]
        self.assertEqual((picture["width"], picture["height"], picture["nb_read_packets"], picture["color_space"]),
                         (1920, 1080, str(96 + 40 + 180), "bt709"))
        self.assertEqual(sound["codec_type"], "audio")
        log = run("ffmpeg", "-hide_banner", "-nostats", "-i", str(self.out), "-map", "0:a", "-af",
                  "ebur128=peak=true:framelog=quiet", "-f", "null", "-", text=True).stderr
        summary = log[log.rindex("Summary:"):]
        self.assertAlmostEqual(float(summary.split("I:")[1].split()[0]), -14, delta=1)
        self.assertLessEqual(float(summary.split("Peak:")[1].split()[0]), -1)
        self.assertIn("00:00:03,300 --> 00:00:04,200", (self.tmp / "salida.srt").read_text(encoding="utf-8"))
        # El primer fotograma de la pieza es el 1 (rojo), no su portada (azul); el último sigue siendo suyo.
        centre = 108 // 2 * 192 + 96
        for frame in (96, 135):
            red, _, blue = self.pixels(frame)[centre]
            self.assertGreater(red, 200, frame)
            self.assertLess(blue, 60, frame)
        # A 2,8 s la ola va por la mitad, con el color del proyecto en su borde y la pieza destapada debajo.
        wave = self.pixels(84)
        self.assertTrue(any(g > 180 and r < 90 and b < 90 for r, g, b in wave), "no se ve el color del proyecto")
        self.assertTrue(any(r > 200 and g < 60 and b < 60 for r, g, b in wave), "la ola no destapa la pieza")
        self.assert_colours()  # pieza sin etiquetas de color
        self.assertEqual(list(self.work.glob("faro-*")), [])

    @requires(MISSING)
    def test_a_piece_tagged_bt709_keeps_its_colours(self):
        self.video(tags=BT709)
        done = self.run_faro()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_colours()


@requires(NO_TOOLS)
class FaroSound(Bench, unittest.TestCase):
    @requires(MISSING)
    def test_each_sound_in_its_place(self):
        """La pieza, cuyo sonido empieza 0,4 s después que su imagen, y el cierre."""
        self.video(sound=HIGH)
        self.remux("-itsoffset", "0.4", maps=("1:v", "0:a"), inputs=2)
        done = self.run_faro()
        self.assertEqual(done.returncode, 0, done.stderr)
        rate = 48000
        out = self.samples(self.out, rate)

        def tone(start, end):
            """La amplitud de los 5000 Hz entre esos segundos."""
            part = out[round(start * rate):round(end * rate)]
            step = 2 * math.pi * 5000 / rate
            return 2 / len(part) * math.hypot(sum(x * math.cos(step * i) for i, x in enumerate(part)),
                                              sum(x * math.sin(step * i) for i, x in enumerate(part)))

        loud = tone(3.8, 4.4)
        self.assertGreater(loud, 1000)
        for start, end in ((0.5, 3.1), (3.22, 3.55), (4.6, 5.5)):
            self.assertLess(tone(start, end), loud / 20, (start, end))
        self.assertGreater(tone(3.63, 3.73), loud / 2)
        # El cierre suena desde el final de la pieza: se parece a su archivo ahí y no en otro sitio.
        rate = 8000
        want = self.samples(SCRIPT.parent / "sonido" / "cierre.flac", rate)[:3 * rate]
        start = round((96 + 40) / 30 * rate)
        got = self.samples(self.out, rate)[start:start + len(want)]
        alike = sum(a * b for a, b in zip(want, got)) / math.sqrt(sum(a * a for a in want) * sum(b * b for b in got))
        self.assertGreater(alike, 0.9)

    @requires(MISSING)
    def test_ffmpeg_does_not_read_the_standard_input(self):
        """Sin `-nostdin`, ffmpeg se come las líneas del `while read` que llame a la herramienta."""
        self.video()
        shim = self.tmp / "bin" / "ffmpeg"
        shim.parent.mkdir()
        log = self.tmp / "ffmpeg.log"
        shim.write_text(f'#!/bin/sh\nprintf \'%s\\n\' "$1 $2 $3 $4" >> \'{log}\'\nexec \'{shutil.which("ffmpeg")}\' "$@"\n')
        shim.chmod(0o755)
        srt = self.tmp / "piece.srt"
        srt.write_text(SRT, encoding="utf-8")
        # Con la salida de subtítulos ocupada por un enlace roto no llega a guardarse nada.
        os.symlink(self.tmp / "no" / "hay.srt", self.tmp / "salida.srt")
        self.rejects("no se pudieron guardar los subtítulos", srt, PATH=f"{shim.parent}{os.pathsep}{os.environ['PATH']}")
        calls = log.read_text().splitlines()
        self.assertTrue(calls)
        self.assertEqual([c for c in calls if "-nostdin" not in c.split()], [])


if __name__ == "__main__":
    unittest.main()
