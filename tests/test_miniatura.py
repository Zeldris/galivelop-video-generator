"""La miniatura: la orden que la saca de la página y la comprueba.

Casos límite de la orden: sin pieza, opción desconocida, varias piezas sin idioma, idioma repetido, dos idiomas en una
carpeta, carpeta que no existe, rutas con espacios, tildes y `#`, sin Playwright.
Del plan: no es JSON, campo repetido, texto de tipo equivocado o vacío, falta un idioma, varios idiomas sin pedirlos;
BOM y NFD.
De la página: falta, error de JavaScript, imagen o fuente que no carga, red y WebSocket, texto distinto o que no se ve,
fuera del cuadro, letra pequeña (también por transform), poco contraste; avisos de palabras y esquina.
De la salida: tamaños, con `--vertical`; todo o nada entre idiomas y al escribir.
"""

import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from media_tools import playwright_dir, requires  # noqa: E402

SCRIPT = ROOT / "scripts" / "miniatura.mjs"
PLAYWRIGHT = playwright_dir()
NODE = shutil.which("node")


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


def page(body, style="", script=""):
    return ('<!doctype html><meta charset="utf-8"><style>*{margin:0}body{position:relative;width:100vw;height:100vh;'
            "overflow:hidden;background:#123}p{position:absolute;left:100px;top:100px;color:#fff;"
            f"font:200px/1 sans-serif;white-space:nowrap}}{style}</style><body>{body}<script>{script}</script>")


def jpeg_size(path):
    data = path.read_bytes()
    at = 2
    while data[at + 1] not in (0xC0, 0xC2):
        at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    height, width = struct.unpack(">HH", data[at + 5:at + 9])
    return width, height


@requires("" if NODE else "no hay node")
class Case(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name)
        self.es = self.tmp / "pieza año #1"
        self.en = self.tmp / "02 en"
        self.es.mkdir()
        self.en.mkdir()

    def piece(self, html, text="Hola mundo"):
        (self.es / "video").mkdir(exist_ok=True)
        (self.es / "video" / "miniatura.html").write_text(html, encoding="utf-8")
        self.plan(json.dumps({"thumbnail": {"text": text}}))

    def plan(self, source):
        (self.es / "plan.json").write_text(source, encoding="utf-8")

    def run_it(self, *args, **env):
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, **env}
        return subprocess.run([NODE, str(SCRIPT), *map(str, args)], capture_output=True, text=True, timeout=120,
                              cwd=self.tmp, env=env)

    def check(self, code, needles, *args, **env):
        done = self.run_it(*args, **env)
        for needle in needles:
            self.assertIn(needle, done.stdout + done.stderr)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr


class Inputs(Case):
    """Lo que se rechaza antes de abrir un navegador."""

    def test_arguments(self):
        self.piece(page("<p>Hola mundo</p>"))
        es, en = f"es={self.es}", f"en={self.en}"
        for needle, args in [("falta la pieza", []), ("opción desconocida «--alto»", [self.es, "--alto"]),
                             ("cada una va como idioma=pieza", [self.es, en]),
                             ("el idioma «es» está repetido", [es, f"es={self.en}"]),
                             ("van a la misma carpeta", [es, f"en={self.es}/"]),
                             ("no existe la carpeta", [self.tmp / "nada"]), ("no existe la carpeta", ["es="])]:
            with self.subTest(needle):
                self.check(2, [needle], *args)

    def test_plan(self):
        self.piece(page(""))
        es, en = f"es={self.es}", f"en={self.en}"
        for needle, source, args in [
                ("no puedo leer", "{", [self.es]),
                ("el campo «text» está repetido", '{"thumbnail":{"text":"a","text":"b"}}', [self.es]),
                ("tiene que ser un texto, o un objeto", '{"thumbnail":{"text":["a"]}}', [self.es]),
                ("tiene que ser un texto, o un objeto", "[]", [self.es]),
                ("y no vacío", '{"thumbnail":{"text":"  "}}', [self.es]),
                ("con varios idiomas", '{"thumbnail":{"text":"a"}}', [es, en]),
                ("no tiene el idioma «en»", '{"thumbnail":{"text":{"es":"a"}}}', [es, en]),
                ("trae varios idiomas", '{"thumbnail":{"text":{"es":"a","en":"b"}}}', [self.es])]:
            with self.subTest(needle, source=source):
                self.plan(source)
                self.check(2, [needle], *args)

    def test_no_page_and_no_playwright(self):
        self.plan('{"thumbnail":{"text":"a"}}')
        self.check(1, ["falta la página"], self.es)
        self.piece(page(""))
        self.check(2, ["no encuentro Playwright"], self.es, GW_PLAYWRIGHT_DIR=str(self.tmp))


@requires(MISSING)
class Browser(Case):
    def outputs(self, piece):
        return [piece / "media" / "miniatura.jpg", piece / "video" / "work" / "miniatura-movil.jpg"]

    def test_two_languages_and_all_or_nothing(self):
        html = page("<p id=t></p>", script="t.innerHTML=location.hash==='#en'?'It<br>draws':'Y<br>también<br>dibuja'")
        # La tilde, descompuesta (NFD) y con otras mayúsculas: es el mismo texto. Con BOM.
        self.piece(html)
        self.plan("\ufeff" + json.dumps({"thumbnail": {"text": {"es": "y TAMBIE\u0301N dibuja", "en": "It draws"}}},
                                        ensure_ascii=False))
        args = [f"es={self.es}", f"en={self.en}"]
        out = self.check(0, ["miniatura.jpg (", "kB)"], *args)
        self.assertNotIn("aviso", out)
        for piece in (self.es, self.en):
            full, mobile = self.outputs(piece)
            self.assertEqual((jpeg_size(full), jpeg_size(mobile)), ((3840, 2160), (336, 189)))
        before = [p.read_bytes() for piece in (self.es, self.en) for p in self.outputs(piece)]
        self.plan(json.dumps({"thumbnail": {"text": {"es": "Y también dibuja", "en": "Something else"}}}))
        self.check(1, ["en: el texto que se ve es «It draws»", "No se ha escrito nada"], *args)
        self.assertEqual([p.read_bytes() for piece in (self.es, self.en) for p in self.outputs(piece)], before)

    def test_write_failure_leaves_everything(self):
        self.piece(page("<p>Hola mundo</p>"))
        full, mobile = self.outputs(self.es)
        full.parent.mkdir()
        full.write_bytes(b"antes")
        mobile.mkdir(parents=True)
        self.check(2, ["todo queda como estaba"], self.es)
        self.assertEqual(full.read_bytes(), b"antes")
        self.assertEqual(os.listdir(full.parent), ["miniatura.jpg"])

    def test_vertical_and_warnings(self):
        self.piece(page('<p style="top:auto;bottom:40px;left:auto;right:0;font-size:120px">uno dos tres cuatro cinco</p>'),
                   "uno dos tres cuatro cinco")
        self.check(1, ["se sale del cuadro"], self.es, "--vertical")
        self.check(0, ["aviso: 5 palabras", "aviso: hay texto en la esquina inferior derecha"], self.es)
        self.piece(page('<p style="font-size:120px">Hola</p>'), "Hola")
        out = self.check(0, [], self.es, "--vertical")
        self.assertNotIn("aviso", out)
        self.assertEqual([jpeg_size(p) for p in self.outputs(self.es)], [(2160, 3840), (336, 597)])

    def cases(self, cases):
        """Varios casos en un solo navegador: cada uno es un «idioma» de la misma página. (fallo, cuerpo[, texto])"""
        names = [f"{a}{b}" for a in "abc" for b in "abcdefghij"][:len(cases)]
        bodies = json.dumps({name: case[1] for name, case in zip(names, cases)}).replace("</", "<\\/")
        self.piece(page("", script=f"const html={bodies}[location.hash.slice(1)];document.body.innerHTML=html;"
                                   "for(const s of document.body.querySelectorAll('script'))(0,eval)(s.text)"))
        self.plan(json.dumps({"thumbnail": {"text": {n: (*c, "Hola mundo")[2] for n, c in zip(names, cases)}}}))
        args = []
        for name in names:
            (self.tmp / name).mkdir(exist_ok=True)
            args.append(f"{name}={self.es if name == 'aa' else self.tmp / name}")
        done = self.run_it(*args)
        for name, case in zip(names, cases):
            lines = [line for line in done.stderr.splitlines() if line.startswith(f"fallo: {name}: ")]
            with self.subTest(case[0], body=case[1][-160:]):
                if case[0]:
                    self.assertIn(case[0], "\n".join(lines), done.stderr)
                else:
                    self.assertEqual(lines, [])
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertFalse((self.es / "media").exists())

    def test_failures_of_the_page(self):
        ok = "<p>Hola mundo</p>"
        self.cases([
            ("error de JavaScript: roto", ok + "<script>throw new Error('roto')</script>"),
            ("no carga la imagen «nada.png»", ok + '<img src="nada.png">'),
            ("no carga la fuente «X»", ok + "<style>@font-face{font-family:X;src:url(nada.woff2)}p{font-family:X}</style>"),
            ("no carga: file:", ok + "<style>body{background-image:url(nada.png)}</style>"),
            ("pide algo a la red: https://example.invalid/", ok + '<img src="https://example.invalid/a.png">'),
            ("pide algo a la red: ws://example.invalid", ok + "<script>new WebSocket('ws://example.invalid/x')</script>"),
        ])

    def test_what_is_read(self):
        hidden = ('<p>Hola mundo</p><p style="display:none">a</p><p style="visibility:hidden">b</p>'
                  '<p style="opacity:0">c</p><p style="color:transparent">d</p><p style="left:-3000px">e</p>'
                  '<p style="top:600px">f</p><div style="position:absolute;left:0;top:500px;width:1920px;height:580px;'
                  'background:#000"></div>')
        svg = ('<svg width="1920" height="1080" viewBox="0 0 960 540"><text x="50" y="200" fill="#fff" '
               'font-size="{}">Hola</text></svg>')
        self.cases([
            (None, hidden),
            (None, svg.format(60), "Hola"),
            ("queda en 7.0 px", svg.format(20), "Hola"),
            ("el texto que se ve es «Adiós»", "<p>Adiós</p>"),
            ("se sale del cuadro", '<p style="left:1600px">Hola mundo</p>'),
            ("se sale del cuadro", '<p style="transform:rotate(-20deg);transform-origin:0 0">Hola mundo</p>'),
            ("queda en 10.5 px", '<p style="font-size:60px">Hola mundo</p>'),
            ("queda en 8.8 px", '<p style="transform:scale(.25);transform-origin:0 0">Hola mundo</p>'),
            ("queda en 7.0 px", '<div style="scale:.2;transform-origin:0 0"><p>Hola mundo</p></div>'),
            ("contraste de 1.00:1", '<p style="color:#123">Hola mundo</p>'),
            ("«mundo» tiene un contraste", '<p>Hola <span style="color:#456">mundo</span></p>'),
            ("contraste de", '<div style="position:absolute;left:0;top:0;width:400px;height:500px;background:#eee">'
                             '</div><p>Hola mundo</p>'),
            ("contraste de", '<p style="opacity:.2">Hola mundo</p>'),
        ])


if __name__ == "__main__":
    unittest.main()
