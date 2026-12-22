"""El motor de vídeo de la skill `gw-media-video` (SM-124): piezas mínimas en una carpeta temporal."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / ".claude" / "skills" / "gw-media-video" / "scripts"
PLAYWRIGHT = os.environ.get("GW_PLAYWRIGHT_DIR") or str(ROOT.parent / "galivelop")
NODE = shutil.which("node")
SCORE = "export default (track, d) => { track.pluck(0, 60); };\n"
CARD = '<p id="a" data-read style="left:20px;top:20px">Hola mundo</p>'


def _missing() -> str:
    """Qué falta para abrir una página; vacío si está todo."""
    if not NODE:
        return "no hay node"
    probe = ("const {existsSync}=require('fs');const {createRequire}=require('module');"
             "const p=createRequire(process.argv[1]+'/x.js')('playwright').chromium.executablePath();"
             "process.exit(existsSync(p)?0:1)")
    if subprocess.run([NODE, "-e", probe, PLAYWRIGHT], capture_output=True, timeout=60).returncode:
        return f"no hay Playwright con Chromium en {PLAYWRIGHT} (GW_PLAYWRIGHT_DIR)"
    return ""


MISSING = _missing()
NO_FFMPEG = "" if shutil.which("ffmpeg") and shutil.which("ffprobe") else "no hay ffmpeg y ffprobe"


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.piece = self.tmp / "piece"
        (self.piece / "video").mkdir(parents=True)

    def write(self, body=CARD, seek="", *, duration="1.2", poster="0.5", score=SCORE):
        (self.piece / "video" / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><meta name="gw-size" content="320x180"><style>*{margin:0}'
            "body{position:relative;width:320px;height:180px;overflow:hidden;background:#fff}"
            f"p{{position:absolute;font:24px/1 sans-serif}}</style><body>{body}"
            f"<script>window.video={{duration:{duration},poster:{poster},seek(t){{{seek}}}}}</script>", encoding="utf-8")
        (self.piece / "video" / "score.mjs").write_text(score, encoding="utf-8")

    def run_video(self, mode, *args, cwd=None, **env):
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, "GW_VIDEO_WORKERS": "2", **env}
        return subprocess.run([NODE, str(SCRIPTS / "video.mjs"), mode, str(self.piece), *args], capture_output=True,
                              text=True, timeout=120, cwd=cwd or self.tmp, env=env)

    def passes(self, *args, **env):
        done = self.run_video(*args, **env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def fails(self, needle, *args, **env):
        done = self.run_video(*args, **env)
        self.assertIn(needle, done.stderr)
        self.assertEqual(done.returncode, 1, done.stderr)


@unittest.skipIf(not NODE, "no hay node")
class NoBrowser(Case):
    def test_score_with_nan_is_an_error(self):
        code = ("import(process.argv[1]).then(({track,wav})=>{const s=track(.2);s.pluck(0,Number(process.argv[2]));"
                "console.log(wav(s).length)}).catch(e=>{console.error(e.message);process.exit(1)})")
        run = [NODE, "-e", code, (SCRIPTS / "synth.mjs").as_uri()]
        self.assertEqual(subprocess.run([*run, "60"], capture_output=True, text=True).stdout.strip(), "35324")
        bad = subprocess.run([*run, "x"], capture_output=True, text=True)
        self.assertIn("the score is not a finite sound", bad.stderr)
        self.assertEqual(bad.returncode, 1)

    def test_note_with_an_invalid_start_length_or_pan_is_an_error(self):
        code = ("import(process.argv[1]).then(({track})=>{const s=track(.2);s.pluck(...JSON.parse(process.argv[2])"
                ".map(Number))}).catch(e=>{console.error(e.message);process.exit(1)})")
        run = [NODE, "-e", code, (SCRIPTS / "synth.mjs").as_uri()]
        for field, note in (("start", ["x", 60]), ("length", [0, 60, 0.1, 0, "x"]), ("pan", [0, 60, 0.1, "x"])):
            with self.subTest(field):
                bad = subprocess.run([*run, json.dumps(note)], capture_output=True, text=True, timeout=60)
                self.assertIn("a note has an invalid start, length or pan", bad.stderr)
                self.assertEqual(bad.returncode, 1)

    def test_playwright_dir_wins_over_the_current_folder(self):
        for name in ("here", "there"):
            package = self.tmp / name / "node_modules" / "playwright"
            package.mkdir(parents=True)
            (package / "index.js").write_text(
                f"exports.chromium={{launch:async()=>{{throw new Error('playwright of {name}')}}}}", encoding="utf-8")
        self.write()
        self.fails("playwright of there", "check", cwd=self.tmp / "here", GW_PLAYWRIGHT_DIR=str(self.tmp / "there"))


@unittest.skipIf(MISSING, MISSING)
class Check(Case):
    def test_text_under_a_wipe_is_not_readable(self):
        self.write(CARD, "kit.wipe(t,'#a',0,1.2,{dur:.5,leave:.5})")
        self.fails('"Hola mundo" holds still and uncovered 0.', "check")

    def test_text_under_a_clipped_ancestor_is_not_readable(self):
        self.write(f'<div style="position:absolute;inset:0;clip-path:inset(0 60% 0 0)">{CARD}</div>')
        self.fails('"Hola mundo" holds still and uncovered 0.0 s', "check")

    def test_clips_that_leave_the_text_whole_are_fine(self):
        bevel = "clip-path:polygon(0 0,calc(100% - 12px) 0,100% 12px,100% 100%,0 100%)"
        self.write(f'<div style="position:absolute;inset:0;{bevel}">'
                   f'<p data-read style="left:20px;top:20px;padding:12px 20px;{bevel}">Hola mundo</p>'
                   '<p data-read style="left:20px;top:90px;clip-path:inset(0);pointer-events:none">Otra <b>línea</b></p></div>')
        self.assertIn("check OK: 1.2 s, 36 frames, 320x180", self.passes("check"))

    def test_a_file_that_fails_after_opening_is_reported(self):
        self.write(CARD + '<div id="b"></div>', "if(t>.4)document.getElementById('b').style.background='url(late.png)'")
        self.fails("late.png", "check")
        self.fails("late.png", "stills", "0.2,0.8")
        self.assertFalse((self.piece / "video" / "work" / "stills.jpg").exists())

    def test_duration_and_poster_are_validated(self):
        for duration in ("0", "-1", "NaN", "Infinity", "undefined"):
            with self.subTest(duration=duration):
                self.write(duration=duration)
                self.fails(f"window.video.duration is {duration}; it must be", "check")
        for poster in ("1.2", "-0.1", "undefined"):
            with self.subTest(poster=poster):
                self.write(poster=poster)
                self.fails(f"window.video.poster is {poster}; it must be", "check")

    def test_stills_needs_seconds_of_the_video(self):
        self.write()
        self.fails("give the seconds to look at", "stills")
        for times, bad in (("0.2,,0.8", '""'), ("0.2,1.2", '"1.2"'), ("-1", '"-1"'), ("0.2,x", '"x"')):
            with self.subTest(times=times):
                self.fails(f"stills: {bad} is not a second of the video", "stills", times)
        self.assertIn("stills.jpg", self.passes("stills", "0.2, 0.8"))

    def test_wipe_with_an_unknown_side(self):
        self.write(CARD, "kit.wipe(t,'#a',0,1,{side:'up'})")
        self.fails('wipe: side "up" is not left, right, top or bottom', "check")


@unittest.skipIf(MISSING or NO_FFMPEG, MISSING or NO_FFMPEG)
class Render(Case):
    def fake_path(self, **programs):
        """Un PATH con node y lo que se pida: el nombre de un programa real o el texto de un guion."""
        folder = Path(tempfile.mkdtemp(dir=self.tmp))
        (folder / "node").symlink_to(NODE)
        for name, script in programs.items():
            (folder / name).write_text(f"#!/bin/sh\n{script}\n", encoding="utf-8")
            (folder / name).chmod(0o755)
        return str(folder)

    def test_render_and_a_failed_one_keeps_the_previous_video(self):
        self.write()
        self.assertIn("36 frames, 1.2", self.passes("render"))
        media = self.piece / "media"
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width", "-of", "json",
                                          str(media / "video.mp4")], capture_output=True, text=True, check=True).stdout)
        self.assertEqual([(s["codec_type"], s.get("width")) for s in info["streams"]], [("video", 320), ("audio", None)])
        before = {p.name: p.read_bytes() for p in media.iterdir()}
        self.assertEqual(set(before), {"video.mp4", "poster.jpg"})

        green = CARD + '<div id="b" style="position:absolute;inset:0;background:#0f0;z-index:-1"></div>'
        # El fotograma 1 no cae en los pasos de `check` y lo dibuja la segunda página.
        late = "if(Math.abs(t-1/30)<.005)document.getElementById('b').style.background='url(late.png)'"
        cases = (("late.png", {"seek": late}, {}),
                 ("the score is not a finite sound", {"score": SCORE.replace("60", "NaN")}, {}),
                 ("ffmpeg not found", {}, {"PATH": self.fake_path()}),
                 ("ffmpeg ended with 3", {}, {"PATH": self.fake_path(ffmpeg="exit 3")}))
        for needle, page, env in cases:
            with self.subTest(needle):
                self.write(green, **page)
                self.fails(needle, "render", **env)
                self.assertEqual({p.name: p.read_bytes() for p in media.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
