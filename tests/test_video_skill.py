"""El motor de vídeo de la skill `gw-media-video` (SM-124): piezas mínimas en una carpeta temporal."""

import io
import json
import math
import os
import shutil
import subprocess
import tempfile
import unittest
import wave
import zlib
from pathlib import Path

from media_tools import playwright_dir, requires

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / ".claude" / "skills" / "gw-media-video" / "scripts"
PLAYWRIGHT = playwright_dir()
NODE = shutil.which("node")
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


def tone(seconds):
    """Un WAV de prueba de `seconds` segundos, en bytes: la música de la pieza base."""
    rate, out = 48000, io.BytesIO()
    with wave.open(out, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"".join(int(3000 * math.sin(2 * math.pi * 330 * n / rate)).to_bytes(2, "little", signed=True)
                                 for n in range(round(seconds * rate))))
    return out.getvalue()


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.music = tone(1.2)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.piece = self.tmp / "piece"
        (self.piece / "video").mkdir(parents=True)

    def write(self, body=CARD, seek="", *, duration="1.2", poster="0.5", score=None):
        (self.piece / "video" / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><meta name="gw-size" content="320x180"><style>*{margin:0}'
            "body{position:relative;width:320px;height:180px;overflow:hidden;background:#fff}"
            f"p{{position:absolute;font:24px/1 sans-serif}}</style><body>{body}"
            f"<script>window.video={{duration:{duration},poster:{poster},seek(t){{{seek}}}}}</script>", encoding="utf-8")
        (self.piece / "video" / "music.wav").write_bytes(self.music)
        score_file = self.piece / "video" / "score.mjs"
        if score is None:
            score_file.unlink(missing_ok=True)
        else:
            score_file.write_text(score, encoding="utf-8")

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


@requires("" if NODE else "no hay node")
class NoBrowser(Case):
    def test_playwright_dir_wins_over_the_current_folder(self):
        for name in ("here", "there"):
            package = self.tmp / name / "node_modules" / "playwright"
            package.mkdir(parents=True)
            (package / "index.js").write_text(
                f"exports.chromium={{launch:async()=>{{throw new Error('playwright of {name}')}}}}", encoding="utf-8")
        self.write()
        self.fails("playwright of there", "check", cwd=self.tmp / "here", GW_PLAYWRIGHT_DIR=str(self.tmp / "there"))


@requires(MISSING or NO_FFMPEG)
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

    def screens(self, body=CARD, seek="", **kwargs):
        """Los avisos de duración de pantalla de un `check` que pasa."""
        self.write(body, seek, **kwargs)
        (self.piece / "video" / "music.wav").write_bytes(tone(float(kwargs.get("duration", "1.2"))))
        done = self.run_video("check")
        self.assertEqual(done.returncode, 0, done.stderr)
        return [line for line in done.stderr.splitlines() if line.startswith("warning: screen")]

    def test_a_screen_too_short_only_warns(self):
        self.assertEqual(self.screens(), ['warning: screen at 0.0 s ("Hola mundo") lasts 1.2 s; it needs at least 2.0 s'])

    def test_a_screen_too_long_warns_unless_there_is_a_voice(self):
        self.assertEqual(self.screens(duration="7"),
                         ['warning: screen at 0.0 s ("Hola mundo") lasts 7.0 s; it should last at most 5.8 s'])
        (self.piece / "video" / "voice.wav").write_bytes(tone(1))
        done = self.run_video("check")
        self.assertNotIn("warning: screen", done.stderr)

    def test_screens_in_their_time_do_not_warn(self):
        """Lo añadido es la misma pantalla, los fundidos de salida no abren otra y lo tecleado no la corta."""
        two = CARD + '<p id="b" data-read style="left:20px;top:90px">Otra línea</p>'
        self.assertEqual(self.screens(two, "kit.show(t,'#a',0,2.6,{dur:.2});kit.show(t,'#b',.5,2.8,{dur:.2})", duration="2.8"), [])
        self.assertEqual(self.screens(CARD, "kit.type(t,'#a','Hola mundo',0,8)", duration="3.5"), [])

    def test_a_warning_quotes_the_text_of_its_own_screen(self):
        seek = "document.getElementById('a').textContent=t<1.45?'Hola mundo':'Adios a todos'"
        self.assertEqual(self.screens(seek=seek, duration="4"),
                         ['warning: screen at 0.0 s ("Hola mundo") lasts 1.5 s; it needs at least 2.0 s'])

    def test_a_number_or_a_cursor_that_changes_does_not_cut_the_screen(self):
        for name, text in (("number", "'Quedan '+(9-Math.floor(t))+' pasos'"), ("cursor", "'Hola mundo'+(t%2<1?'_':'')")):
            with self.subTest(name):
                self.assertEqual(self.screens(seek=f"document.getElementById('a').textContent={text}", duration="3"), [])

    def test_the_maximum_allows_for_images_and_a_moving_background(self):
        """30 caracteres y 3 imágenes: la guía pide 5,5 s, y la página no declara las imágenes."""
        card = '<p data-read style="left:20px;top:20px;font-size:14px">Treinta caracteres justos aquí.</p>'
        self.assertEqual(self.screens(card, duration="5.5"), [])

    def test_a_new_text_starts_a_new_screen_and_code_counts_twice(self):
        seek = "document.getElementById('a').textContent=t<2.45?'Hola mundo':'Adios a todos'"
        self.assertEqual(self.screens(seek=seek, duration="4"),
                         ['warning: screen at 2.5 s ("Adios a todos") lasts 1.5 s; it needs at least 2.0 s'])
        code = '<p data-read style="left:20px;top:20px"><code>npm run build:all</code></p>'
        self.assertEqual(self.screens(code, duration="2.5"),
                         ['warning: screen at 0.0 s ("npm run build:all") lasts 2.5 s; it needs at least 2.8 s'])
        self.assertEqual(self.screens('<script>document.documentElement.lang="en"</script>' + code, duration="2.5"), [])

    def test_only_the_highlighted_line_of_a_terminal_counts(self):
        def terminal(line, mark=' class="hi"', tag="div"):
            row = '<{0} style="white-space:pre"{1}>{2}</{0}>'
            return ('<div data-read style="position:absolute;left:20px;top:20px">'
                    + row.format(tag, mark, line) + row.format("div", "", "compiled_module_ok__") + "</div>")
        output = "compilation_finished_correctly"
        cases = (("command", terminal("$ npm run build:all"), "3.0"), ("output", terminal(output), "2.5"),
                 ("in pre", terminal(output, tag="pre"), "4.5"), ("no highlight", terminal(output, ""), "3.8"))
        for name, body, need in cases:
            with self.subTest(name):
                line, = self.screens(body, duration="2")
                self.assertIn(f"lasts 2.0 s; it needs at least {need} s", line)

    def test_text_that_stays_from_the_screen_before_does_not_count_again(self):
        two = ('<p data-read style="left:20px;top:20px;font-size:14px">Un título que se queda puesto</p>'
               '<p id="b" data-read style="left:20px;top:90px">Hola mundo</p>')
        seek = "document.getElementById('b').textContent=t<3.45?'Hola mundo':'Adios a todos'"
        self.assertEqual(self.screens(two, seek, duration="6"), [])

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


    def drawing(self):
        """d.png: 100x100, la mitad izquierda transparente y la derecha opaca."""
        def chunk(kind, data):
            return len(data).to_bytes(4, "big") + kind + data + zlib.crc32(kind + data).to_bytes(4, "big")
        rows = (b"\0" + b"\0\0\0\0" * 50 + b"\x20\x60\xa0\xff" * 50) * 100
        (self.piece / "video" / "d.png").write_bytes(
            b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", bytes([0, 0, 0, 100, 0, 0, 0, 100, 8, 6, 0, 0, 0]))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))

    def scene(self, before="", after="", *, box="", seek=""):
        """El dibujo ocupa x 100-200 (opaco desde 150) e y 60-160, entre lo que va detrás y lo que va delante."""
        self.drawing()
        img = '<img src="d.png" style="position:absolute;left:100px;top:60px">'
        self.write(f"{CARD}{before}<div {box}>{img}</div>{after}", seek)

    def line(self, d, extra=""):
        return ('<svg width="320" height="180" style="position:absolute;left:0;top:0">'
                f'<path id="l" {extra} d="{d}" fill="none" stroke="#c90" stroke-width="4"/></svg>')

    def test_a_line_over_a_drawing_is_an_error(self):
        self.scene(after=self.line("M0 100H320"), seek="document.getElementById('l').style.visibility=t>.35&&t<.75?'':'hidden'")
        self.fails("- path#l paints over d.png at 0.4-0.7 s: put it behind, or declare it with data-over", "check")

    def test_whatever_paints_over_a_drawing_is_an_error(self):
        at = "position:absolute;left:160px;top:80px"
        cases = {"text": (f'<div id="o" style="{at}">Hola</div>', "div#o"),
                 "background": (f'<div id="o" style="{at};width:9px;height:9px;background:#c90"></div>', "div#o"),
                 "border": ('<div id="o" style="position:absolute;inset:5px;top:100px;border-top:2px solid #c90"></div>', "div#o"),
                 "moved line": (f'<div style="position:absolute;transform:translate(150px) scale(.5)">{self.line("M0 160H320")}</div>',
                                "path#l"),
                 "before": ('<style>#o::before{content:"";position:absolute;inset:0;background:#c90}</style>'
                            f'<div id="o" style="{at};width:30px;height:30px"></div>', "div#o")}
        for name, (after, who) in cases.items():
            with self.subTest(name):
                self.scene(after=after)
                self.fails(f"{who} paints over d.png at 0.0-1.1 s", "check")

    def test_a_pseudo_element_that_appears_later(self):
        self.scene(before='<style>#o.on::after{content:"";position:absolute;inset:0;background:#c90}</style>',
                   after='<div id="o" style="position:absolute;left:160px;top:80px;width:30px;height:30px"></div>',
                   seek="document.getElementById('o').classList.toggle('on',t>.55)")
        self.fails("div#o paints over d.png at 0.6-1.1 s", "check")

    def test_data_over_around_the_drawing_itself_does_not_declare(self):
        self.drawing()
        self.write(f'{CARD}<div data-over><img src="d.png" style="position:absolute;left:100px;top:60px">'
                   f'{self.line("M0 100H320")}</div>')
        self.fails("path#l paints over d.png", "check")

    def test_what_does_not_cover_a_drawing_is_fine(self):
        cases = {"behind": {"before": self.line("M0 100H320")},
                 "declared": {"after": self.line("M0 100H320", "data-over")},
                 "declared by an ancestor": {"after": f'<div data-over>{self.line("M0 100H320")}</div>'},
                 "transparent pixels": {"after": self.line("M0 100H140")},
                 "gap of a dash": {"after": self.line("M0 100H320", 'stroke-dasharray="140 70"')},
                 "faint": {"after": f'<div style="opacity:.01">{self.line("M0 100H320")}</div>'},
                 "empty container": {"after": '<div style="position:absolute;inset:0"></div>'}}
        for name, parts in cases.items():
            with self.subTest(name):
                self.scene(**parts)
                self.assertIn("check OK", self.passes("check"))


@requires(MISSING or NO_FFMPEG)
class Render(Case):
    def fake_path(self, **programs):
        """Un PATH con node y lo que se pida: el nombre de un programa real o el texto de un guion."""
        folder = Path(tempfile.mkdtemp(dir=self.tmp))
        (folder / "node").symlink_to(NODE)
        for name, script in programs.items():
            (folder / name).write_text(f"#!/bin/sh\n{script}\n", encoding="utf-8")
            (folder / name).chmod(0o755)
        return str(folder)

    def renders(self):
        log = self.piece / "video" / "renders.jsonl"
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def test_a_render_time_that_cannot_be_written_only_warns(self):
        self.write()
        (self.piece / "video" / "renders.jsonl").mkdir()
        done = self.run_video("render")
        self.assertIn("warning: the render time was not written", done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_render_and_a_failed_one_keeps_the_previous_video(self):
        self.write()
        self.passes("check")
        self.assertEqual(self.renders(), [])
        self.assertIn("36 frames, 1.2", self.passes("render"))
        media = self.piece / "media"
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width", "-of", "json",
                                          str(media / "video.mp4")], capture_output=True, text=True, check=True).stdout)
        self.assertEqual([(s["codec_type"], s.get("width")) for s in info["streams"]], [("video", 320), ("audio", None)])
        before = {p.name: p.read_bytes() for p in media.iterdir()}
        self.assertEqual(set(before), {"video.mp4", "poster.jpg"})
        line, = self.renders()
        self.assertEqual((set(line), line["ok"]), ({"at", "seconds", "ok"}, True))
        self.assertRegex(line["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
        self.assertGreater(line["seconds"], 0)

        green = CARD + '<div id="b" style="position:absolute;inset:0;background:#0f0;z-index:-1"></div>'
        # El fotograma 1 no cae en los pasos de `check` y lo dibuja la segunda página.
        late = "if(Math.abs(t-1/30)<.005)document.getElementById('b').style.background='url(late.png)'"
        cases = (("late.png", {"seek": late}, {}),
                 ("music by code was removed", {"score": "export default () => {};\n"}, {}),
                 ("ffmpeg not found", {}, {"PATH": self.fake_path()}),
                 ("ffmpeg ended with 3", {}, {"PATH": self.fake_path(ffmpeg="exit 3")}))
        for needle, page, env in cases:
            with self.subTest(needle):
                self.write(green, **page)
                self.fails(needle, "render", **env)
                self.assertEqual({p.name: p.read_bytes() for p in media.iterdir()}, before)
        self.assertEqual([line["ok"] for line in self.renders()], [True] + [False] * len(cases))


if __name__ == "__main__":
    unittest.main()
