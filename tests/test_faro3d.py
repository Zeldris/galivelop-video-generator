"""El faro en 3D (`faro.mjs --3d`, GVV-36) con capas pequeñas de pega: montaje, textos, sonido y capas que faltan."""

import os
import shutil
import subprocess
import unittest

from media_tools import requires
from test_cartela import MISSING, NO_TOOLS, NODE, PLAYWRIGHT
import test_faro
from test_faro import HIGH, ROOT, SCRIPT, SRT, run

SIZE = "1920x1080"
TAKEN = {"entrada": (150, range(114, 150)), "cierre": (180, range(0, 24))}


def png(path, colour, filters="null", fmt="rgba"):
    run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c={colour}:s={SIZE},format=rgba,{filters},format={fmt}",
        "-frames:v", "1", str(path))


@requires(NO_TOOLS)
class Faro3d(unittest.TestCase):
    # Las ayudas de los tests del faro 2D, sin repetir sus casos.
    setUp = test_faro.Faro.setUp
    video = test_faro.Faro.video
    pixels = test_faro.Faro.pixels
    samples = test_faro.Faro.samples

    def layers(self):
        """Fondo gris oscuro; haz invisible; la ola, ninguna pintura, con máscara a media pantalla izquierda y un borde arriba."""
        root = self.tmp / "capas"
        made = self.tmp / "pngs"
        made.mkdir()
        png(made / "fondo.png", "0x202020", fmt="rgb24")
        png(made / "nada.png", "black@0.0")
        png(made / "mask.png", "black", "drawbox=w=960:h=1080:color=white:t=fill", "gray")
        png(made / "edge.png", "black", "drawbox=w=1920:h=40:color=white:t=fill", "gray")
        for name, (frames, wave) in TAKEN.items():
            base = root / name / "estable-pega"
            for layer, source, which in (("fondo", "fondo", range(frames)), ("haz", "nada", range(frames)), ("ola", "nada", wave),
                                         ("ola-mascara", "mask", wave), ("ola-borde", "edge", wave)):
                (base / layer).mkdir(parents=True)
                for i in which:
                    os.link(made / f"{source}.png", base / layer / f"{i:04d}.png")
        return root

    def mount(self, *extra, script=SCRIPT, **env):
        env.setdefault("GVV_FARO_CAPAS", str(self.tmp / "capas"))
        args = [str(self.piece), str(self.out), "#00FF00", "es", *map(str, extra)]
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, "TMPDIR": str(self.work), **env}
        return subprocess.run([NODE, str(script), "--3d", *args], capture_output=True, text=True, timeout=600, cwd=self.tmp, env=env)

    def bright(self, frame):
        """Cuántos puntos claros (texto) hay en la zona del nombre de la entrada."""
        image = self.pixels(frame)
        return sum(1 for y in range(27, 87) for x in range(64, 180) if min(image[y * 192 + x]) > 150)

    def tone(self, out, rate, start, end):
        part = out[round(start * rate):round(end * rate)]
        return (sum(x * x for x in part) / len(part)) ** 0.5

    @requires(MISSING)
    def test_the_whole_3d_mount(self):
        self.video(sound=HIGH)
        self.layers()
        srt = self.tmp / "piece.srt"
        srt.write_text(SRT, encoding="utf-8")
        done = self.mount(srt)
        self.assertEqual(done.returncode, 0, done.stderr)
        total = 150 + 40 + 180
        count = run("ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries",
                    "stream=nb_read_packets", "-of", "csv=p=0", str(self.out), text=True).stdout.strip()
        self.assertEqual(count, str(total))
        self.assertIn("00:00:05,100 --> 00:00:06,000", (self.tmp / "salida.srt").read_text(encoding="utf-8"))
        # Sin haz, el texto no está al principio y el fundido de seguridad lo completa antes de los 85.
        self.assertEqual(self.bright(60), 0)
        self.assertGreater(self.bright(100), 300)
        # La máscara deja ver la pieza (roja) solo donde es blanca; el borde lleva el color del proyecto.
        wave = self.pixels(130)
        red, green, blue = wave[54 * 192 + 40]
        self.assertGreater(red, 200)
        self.assertLess(green + blue, 90)
        self.assertLess(wave[100 * 192 + 150][0], 60)  # abajo, lejos del texto
        self.assertGreater(wave[1 * 192 + 100][1], 200)
        self.assertLess(wave[1 * 192 + 100][0], 90)
        for frame in (150, 189):  # la pieza, desde su fotograma 1
            red, _, blue = self.pixels(frame)[54 * 192 + 96]
            self.assertGreater(red, 200, frame)
            self.assertLess(blue, 60, frame)
        # El cierre: tras el fundido de 159 a 177, negro del todo.
        self.assertGreater(max(max(p) for p in self.pixels(190 + 150)), 150)
        self.assertLess(max(max(p) for p in self.pixels(190 + 178)), 8)
        # El sonido de la entrada (3,2 s) entra a los 1,4 s: antes no suena nada.
        rate = 8000
        out = self.samples(self.out, rate)
        self.assertLess(self.tone(out, rate, 0.1, 1.3), 30)
        self.assertGreater(self.tone(out, rate, 3.6, 4.4), 300)

    @requires(MISSING)
    def test_a_five_second_entry_sound_is_used_without_delay(self):
        copy = self.tmp / "repo"
        for part in ("content/marca/faro", ".claude/skills/gw-media-video/scripts"):
            shutil.copytree(ROOT / part, copy / part)
        run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=880:sample_rate=48000:duration=5",
            str(copy / "content/marca/faro/sonido/entrada-5.flac"))
        self.video()
        self.layers()
        done = self.mount(script=copy / "content/marca/faro/faro.mjs")
        self.assertEqual(done.returncode, 0, done.stderr)
        rate = 8000
        self.assertGreater(self.tone(self.samples(self.out, rate), rate, 0.1, 1.3), 300)

    def test_missing_layers(self):
        self.video()
        root = self.layers()
        lost = root / "cierre" / "estable-pega" / "haz" / "0099.png"
        lost.unlink()
        for needle, folder in (("faltan las capas del faro 3D: no está " + str(lost), root),
                               ("faltan las capas del faro 3D: no hay ninguna carpeta estable-*", self.tmp / "vacia")):
            with self.subTest(needle):
                done = self.mount(GVV_FARO_CAPAS=str(folder))
                self.assertIn(needle, done.stderr)
                self.assertEqual(done.returncode, 1)
                self.assertFalse(self.out.exists())
        done = self.mount(GVV_FARO_CAPAS="", HOME=str(self.tmp))
        self.assertIn("no se lee «salida»", done.stderr)


if __name__ == "__main__":
    unittest.main()
