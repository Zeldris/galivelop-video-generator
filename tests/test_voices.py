"""voices.mjs: cada grabación de la narración suena entera en el vídeo (error del 2026-12-28: la voz partida)."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from media_tools import ROOT, requires

SCRIPT = ROOT / ".claude" / "skills" / "gw-media-video" / "scripts" / "voices.mjs"


@requires("" if shutil.which("node") and shutil.which("ffmpeg") else "faltan node o ffmpeg")
class Voices(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        # Dos «frases»: ruido con un volumen que sube y baja a su aire, como las sílabas.
        for name, seed, pace in (("01.wav", 1, 11), ("02.wav", 2, 17)):
            expr = f"(random({seed})*2-1)*0.4*abs(sin({pace}*t)*sin(3.1*t*t)+0.05)"
            self.ffmpeg("-f", "lavfi", "-i", f"aevalsrc='{expr}':s=24000:d=6", str(self.folder / name))
        self.list = self.folder / "voices.json"
        self.list.write_text(json.dumps(["01.wav", "02.wav"]), encoding="utf-8")

    def ffmpeg(self, *args):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, timeout=120)

    def film(self, graph):
        out = self.folder / "film.m4a"
        self.ffmpeg("-i", str(self.folder / "01.wav"), "-i", str(self.folder / "02.wav"), "-filter_complex", graph,
                    "-map", "[a]", "-c:a", "aac", "-b:a", "192k", str(out))
        done = subprocess.run(["node", str(SCRIPT), str(out), str(self.list)], capture_output=True, text=True, timeout=300)
        return done.returncode, done.stdout

    def test_whole_recordings_pass(self):
        code, out = self.film("[0:a]adelay=500:all=1[x];[1:a]adelay=7500:all=1[y];[x][y]amix=inputs=2:normalize=0[a]")
        self.assertEqual(code, 0, out)

    def test_a_split_recording_fails(self):
        code, out = self.film("[0:a]asplit[p][q];[p]atrim=0:3,adelay=500:all=1[x];[q]atrim=3:6,asetpts=PTS-STARTPTS,"
                              "adelay=5500:all=1[z];[1:a]adelay=9500:all=1[y];[x][z][y]amix=inputs=3:normalize=0[a]")
        self.assertEqual(code, 1, out)
        self.assertIn("01.wav is split", out)

    def test_a_long_gap_fails_unless_it_is_explained(self):
        graph = "[0:a]adelay=500:all=1[x];[1:a]adelay=11500:all=1[y];[x][y]amix=inputs=2:normalize=0[a]"
        code, out = self.film(graph)
        self.assertEqual(code, 1, out)
        self.assertIn("of gap before 02.wav", out)
        self.list.write_text(json.dumps({"files": ["01.wav", "02.wav"], "maxGap": 6, "why": "una pausa querida"}), encoding="utf-8")
        self.assertEqual(self.film(graph)[0], 0)

    def test_a_missing_recording_fails(self):
        code, out = self.film("[0:a]adelay=500:all=1[a];[1:a]anullsink")
        self.assertEqual(code, 1, out)
        self.assertIn("02.wav is not heard", out)


if __name__ == "__main__":
    unittest.main()
