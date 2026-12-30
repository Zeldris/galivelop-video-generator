"""La entrada del faro en vertical y en cuadrado (`entrada-formato.mjs`, P-38g8ff): la cortinilla descubre el nombre."""

import os
import subprocess
import unittest

from media_tools import requires
from test_cartela import MISSING, NODE, PLAYWRIGHT
import test_faro
from test_faro import ROOT, run

SCRIPT = ROOT / "content" / "marca" / "faro" / "entrada-formato.mjs"


class FaroFormatos(unittest.TestCase):
    setUp = test_faro.Faro.setUp

    def layers(self, name, size):
        """Fondo oscuro y un haz negro que lo tapa todo: si el haz descubriera el nombre, saldría entero desde el principio."""
        base = self.tmp / "capas" / name / "estable-pega"
        for layer, colour, fmt, which in (("fondo", "0x101010", "rgb24", range(150)), ("haz", "0x101010", "rgba", range(150)),
                                          ("ola", "black@0.0", "rgba", range(114, 150)), ("ola-mascara", "black", "gray", range(114, 150)),
                                          ("ola-borde", "black", "gray", range(114, 150))):
            (base / layer).mkdir(parents=True)
            source = base / f"{layer}.png"
            run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c={colour}:s={size},format={fmt}", "-frames:v", "1", str(source))
            for i in which:
                os.link(source, base / layer / f"{i:04d}.png")

    def mount(self, *args):
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, "TMPDIR": str(self.work), "GVV_FARO_CAPAS": str(self.tmp / "capas")}
        return subprocess.run([NODE, str(SCRIPT), *args], capture_output=True, text=True, timeout=600, cwd=self.tmp, env=env)

    def lit(self, frame, width, height):
        """Los puntos claros (el nombre) del fotograma, como (x, y)."""
        raw = run("ffmpeg", "-loglevel", "error", "-i", str(self.out), "-vf", f"select=eq(n\\,{frame}),scale={width}:{height}",
                  "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "-").stdout
        self.assertEqual(len(raw), width * height)
        return {(i % width, i // width) for i, value in enumerate(raw) if value > 60}

    @requires(MISSING)
    def test_the_wipe_uncovers_the_name(self):
        for name, width, height, box in (("vertical", 1080, 1920, (90, 200, 990, 890)), ("cuadrado", 1080, 1080, (60, 60, 1020, 500))):
            with self.subTest(name):
                self.out = self.tmp / f"{name}.mp4"
                self.layers(f"entrada-{name}", f"{width}x{height}")
                done = self.mount(name, str(self.out), "#00FF00")
                self.assertEqual(done.returncode, 0, done.stderr)
                w, h = width // 4, height // 4
                whole = self.lit(100, w, h)
                self.assertGreater(len(whole), 3000)
                left, top, right, bottom = (v / 4 for v in box)  # la zona libre que da galivelop-anime-generator
                self.assertTrue(all(left <= x <= right and top <= y <= bottom for x, y in whole))
                part = [len(self.lit(n, w, h)) / len(whole) for n in (0, 14, 36, 54, 72)]
                self.assertEqual(part[:2], [0, 0])
                self.assertTrue(0.02 < part[2] < part[3] < 0.98, part)
                self.assertGreater(part[4], 0.99)
                # Baja en diagonal: a media cortinilla, lo de la derecha está descubierto hasta más abajo que lo de la izquierda.
                half = self.lit(43, w, h)
                hidden = whole - half
                self.assertLess(sum(y for _, y in half) / len(half), sum(y for _, y in hidden) / len(hidden))
                row = {y for _, y in half} & {y for _, y in hidden}
                self.assertTrue(row)
                mean = lambda points: (lambda xs: sum(xs) / len(xs))([x for x, y in points if y in row])
                self.assertGreater(mean(half), mean(hidden))

    @requires("" if NODE else "node")
    def test_bad_arguments(self):
        for args in (("apaisado", "a.mp4", "#00FF00"), ("vertical", "a.mov", "#00FF00"), ("vertical", "a.mp4", "verde")):
            with self.subTest(args):
                done = self.mount(*args)
                self.assertEqual(done.returncode, 1)
                self.assertIn("uso: node entrada-formato.mjs", done.stderr)


if __name__ == "__main__":
    unittest.main()
