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
            expr = f"(random({seed})*2-1)*0.4*abs(sin({pace}*t+1)*cos(3.1*t*t)+0.05)"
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

    def cut(self, *stretches, after=""):
        """El vídeo con 01.wav hecha de sus trozos (desde, hasta, silencio delante) y `after` detrás."""
        split = "".join(f"[p{i}]" for i in range(len(stretches)))
        graph = [f"[0:a]asplit={len(stretches)}{split}"]
        for i, (start, end, silence) in enumerate(stretches):
            graph.append(f"[p{i}]atrim={start}:{end},asetpts=PTS-STARTPTS,adelay={int(silence * 1000)}:all=1[q{i}]")
        joined = "".join(f"[q{i}]" for i in range(len(stretches)))
        graph.append(f"{joined}concat=n={len(stretches)}:v=0:a=1[one]")
        graph.append(after or "[1:a]anullsink;[one]anull[a]")
        if not after:
            self.list.write_text(json.dumps(["01.wav"]), encoding="utf-8")
        return self.film(";".join(graph))

    def fails(self, needle, *stretches, **kwargs):
        code, out = self.cut(*stretches, **kwargs)
        self.assertEqual(code, 1, f"{stretches}: {out}")
        self.assertIn(needle, out, f"{stretches}")

    def test_a_split_near_the_end_fails(self):
        for silence in (0.4, 1, 3):
            self.fails(f"01.wav is split: {silence} s", (0, 4.8, 0.5), (4.8, 6, silence))
        then = "[one][1:a]concat=n=2:v=0:a=1[a]"
        self.fails("01.wav is split: 0.4 s", (0, 4.8, 0.5), (4.8, 6, 0.4), after=then)

    def test_a_recording_without_its_end_fails(self):
        for lost in (0.5, 1, 2, 3.5):
            self.fails("01.wav does not sound as recorded near second", (0, 6 - lost, 0.5))

    def test_a_stretch_taken_out_near_the_end_fails(self):
        self.fails("01.wav does not sound as recorded", (0, 4.5, 0.5), (5.1, 6, 0))

    def test_a_split_near_the_start_fails(self):
        for silence in (0.1, 0.4):
            self.fails("01.wav does not sound as recorded near second", (0, 0.6, 0.5), (0.6, 6, silence))

    def test_a_recording_without_its_start_fails(self):
        for lost in (0.2, 0.5):
            self.fails("01.wav does not sound as recorded near second", (lost, 6, 0.5))

    def test_music_8_db_under_the_voice_passes(self):
        music = "aevalsrc='(random(3)*2-1)*0.08':s=24000:d=14"
        code, out = self.film(f"[0:a]adelay=500:all=1[x];[1:a]adelay=7500:all=1[y];{music}[m];"
                              "[x][y][m]amix=inputs=3:normalize=0[a]")
        self.assertEqual(code, 0, out)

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
