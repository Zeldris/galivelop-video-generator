"""Los clips grabados (GVV-32): `video/clips.json`, `kit.clip`, sus reglas 7 y 8, y la espera del motor a las imágenes que cambian de archivo.

Las tomas de prueba llevan su número de fotograma pintado: ocho franjas, blanca o negra, una por bit."""

import hashlib
import json
import os
import shutil
import subprocess
import unittest

from media_tools import requires
from test_diagram import HARNESS
from test_trailer import img, layer, png, world
from test_video_skill import CARD, MISSING, NODE, NO_FFMPEG, SCRIPTS, Case

BITS = "geq=lum='if(mod(floor(N/pow(2,floor(X*8/W))),2),235,16)':cb=128:cr=128"
SEEN = '<img id="v" style="position:absolute;left:0;top:0;width:160px;height:90px">'
NOTICE = '<p data-read data-trimmed="{}" style="left:10px;top:120px;{}">Espera recortada</p>'
HIDDEN = 255


def ffmpeg(*args, data=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin" if data is None else "-y", "-y", *map(str, args)], input=data,
                          capture_output=True, timeout=60, check=True).stdout


def numbers(file, crop=""):
    """El número pintado en cada fotograma de `file`: vídeo, imagen o serie `%05d.jpg`."""
    raw = ffmpeg("-i", file, "-vf", f"{crop}format=gray,scale=8:1:flags=area", "-f", "rawvideo", "-")
    return [sum(1 << b for b in range(8) if raw[i + b] > 128) for i in range(0, len(raw), 8)]


def pixel(file):
    return tuple(ffmpeg("-i", file, "-frames:v", "1", "-vf", "crop=2:2:20:20,scale=1:1:flags=area,format=rgb24", "-f", "rawvideo", "-"))


class Footage(Case):
    def film(self, name="toma.mp4", *, rate=30, seconds=4, size="160x90", chain="", before=(), after=()):
        file = self.piece / "video" / "clips" / name
        file.parent.mkdir(exist_ok=True)
        ffmpeg("-f", "lavfi", "-i", f"color=s={size}:r={rate}:d={seconds},{BITS}{chain}", *before,
               "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p" if "x90" in size else "yuv444p", *after, file)
        return file

    def clips(self, raw=None, **clips):
        """Escribe `clips.json`; a cada clip le pone el archivo de siempre y su huella si no los trae."""
        for clip in clips.values():
            clip.setdefault("file", "clips/toma.mp4")
            file = self.piece / "video" / clip["file"]
            if file.is_file():
                clip.setdefault("sha256", hashlib.sha256(file.read_bytes()).hexdigest())
        (self.piece / "video" / "clips.json").write_text(raw if raw is not None else json.dumps(clips), encoding="utf-8")

    def frames(self, name):
        return self.piece / "video" / "work" / "clips" / name


@requires("" if NODE else "no hay node")
class Shape(Case):
    def test_every_mistake_names_the_clip_and_the_cause(self):
        good = {"file": "clips/a.mp4", "sha256": "x", "parts": [[1, 2], [2, 3]]}
        cases = [
            ("{", "clips.json is not valid JSON"),
            ("[]", "clips.json must be an object"),
            ({"a.b": good}, 'clip "a.b": a name has only letters'),
            ({"../a": good}, 'clip "../a": a name has only letters'),
            ('{"__proto__": {"file": "clips/a.mp4", "sha256": "x", "parts": [[1, 2]]}}', 'clip "__proto__": JavaScript keeps that name for itself'),
            ({"a": 3}, 'clip "a": it must be {'),
            ({"a": {**good, "from": 1}}, 'clip "a": "from" is not a field; there are file, sha256, parts, width'),
            ({"a": {**good, "file": 3}}, 'clip "a": "file" must be the path'),
            ({"a": {**good, "file": "../b.mp4"}}, 'clip "a": "file" is ../b.mp4: it must be inside video/'),
            ({"a": {**good, "file": "/b.mp4"}}, 'clip "a": "file" is /b.mp4: it must be inside video/'),
            ({"a": {**good, "width": 0}}, 'clip "a": "width" is 0; it must be a whole number'),
            ({"a": {**good, "width": 10.5}}, 'clip "a": "width" is 10.5; it must be a whole number'),
            ({"a": {**good, "parts": []}}, 'clip "a": "parts" must be a list'),
            ({"a": {**good, "parts": [1, 2]}}, 'clip "a": part 1 is not [start, end]'),
            ({"a": {**good, "parts": [[1, "2"]]}}, 'clip "a": part 1 is not [start, end]'),
            ({"a": {**good, "parts": [[-1, 2]]}}, 'clip "a": part 1 starts at -1, before the file'),
            ({"a": {**good, "parts": [[2, 2]]}}, 'clip "a": part 1 ends (2) before it starts (2)'),
            ({"a": {**good, "parts": [[2, 2.01]]}}, 'clip "a": part 1 lasts 0.01 s, less than a frame'),
            ({"a": {**good, "parts": [[1, 3], [2, 4]]}}, 'clip "a": part 2 starts at 2, before the previous one ends (3)'),
            ({"a": {**good, "parts": [[3, 4], [1, 2]]}}, 'clip "a": part 2 starts at 1, before the previous one ends (4)'),
            ({"a": 3, "b": 4}, 'clip "b": it must be {'),
            ({"a": good, "b": {**good, "file": "clips/../c/..b.mp4", "width": 20}}, ""),
        ]
        script = ("const {parseClips}=await import(process.argv[1]);const out=[];"
                  "for(const c of JSON.parse(process.argv[2])){try{parseClips(c,'/p/video',30);out.push('')}catch(e){out.push(e.message)}}"
                  "console.log(JSON.stringify(out))")
        texts = [c if isinstance(c, str) else json.dumps(c) for c, _ in cases]
        done = subprocess.run([NODE, "--input-type=module", "-e", script, (SCRIPTS / "clips.mjs").as_uri(), json.dumps(texts)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        for (_, needle), got in zip(cases, json.loads(done.stdout), strict=True):
            with self.subTest(needle=needle):
                self.assertIn(needle, got)
                self.assertEqual(bool(needle), bool(got), got)


@requires(MISSING or NO_FFMPEG)
class Rule8(Footage):
    def test_the_footage_is_the_one_that_was_said(self):
        file = self.film(seconds=2)
        real = hashlib.sha256(file.read_bytes()).hexdigest()
        self.write()
        # Sin Playwright a mano, en todos los modos: el error sale antes de abrir el navegador.
        self.clips(a={"sha256": "0" * 64, "parts": [[0, 1]]})
        for mode in ("check", "stills", "render", "brief", "mix"):
            with self.subTest(mode=mode):
                self.fails(f'clip "a": clips/toma.mp4 is not the file of its "sha256" ({"0" * 64}): this one is {real}', mode, "0.5",
                           GW_PLAYWRIGHT_DIR=str(self.tmp))
        text = file.parent / "texto.mp4"
        text.write_text("no es un vídeo")
        self.film("solo.mp4", seconds=1)
        self.film("hdr.mp4", seconds=1, chain=",setparams=color_trc=smpte2084")
        # Una grabación que llega por una tubería no puede volver atrás a escribir cuánto dura.
        (file.parent / "tuberia.mkv").write_bytes(ffmpeg("-i", file.parent / "solo.mp4", "-c", "copy", "-f", "matroska", "-"))
        outside = self.tmp / "fuera.mp4"
        file.rename(outside)
        (file.parent / "enlace.mp4").symlink_to(outside)
        ffmpeg("-f", "lavfi", "-i", "sine=d=1", file.parent / "voz.wav")
        self.clips(gone={"parts": [[0, 1]], "sha256": real}, link={"file": "clips/enlace.mp4", "parts": [[0, 1]]},
                   text={"file": "clips/texto.mp4", "parts": [[0, 1]]}, voice={"file": "clips/voz.wav", "parts": [[0, 1]]},
                   hdr={"file": "clips/hdr.mp4", "parts": [[0, 1]]}, pipe={"file": "clips/tuberia.mkv", "parts": [[0, 1]]},
                   long={"file": "clips/solo.mp4", "parts": [[0, 0.5], [0.6, 1.1]]}, wide={"file": "clips/solo.mp4", "parts": [[0, 1]], "width": 161})
        done = self.run_video("check", GW_PLAYWRIGHT_DIR=str(self.tmp))
        for needle in ('clip "gone": clips/toma.mp4 is not in video/', 'clip "link": clips/enlace.mp4 is a link to a file outside video/',
                       'clip "text": ffprobe ended with', 'clip "voice": it has no picture', 'clip "hdr": it is HDR',
                       'clip "pipe": it does not say how long it lasts, as when a recording is cut off or comes through a pipe: remake it with "ffmpeg -i old -c copy new"',
                       'clip "long": part 2 ends at 1.1 and clips/solo.mp4 lasts 1 s',
                       'clip "wide": "width" is 161 and clips/solo.mp4 has 160: there are no more pixels'):
            self.assertIn(needle, done.stderr)
        self.assertEqual(done.returncode, 1)

    def test_extraction(self):
        self.film(seconds=4, before=("-f", "lavfi", "-i", "sine=d=4"), after=("-shortest",))
        self.film("rapida.mp4", rate=60, seconds=3)
        # El fotograma 30 dura dos segundos: del 31 al 89 no existen.
        self.film("variable.mkv", chain=",select='not(between(n,31,89))'", after=("-fps_mode", "vfr"))
        self.film("impar.mkv", size="161x91", seconds=1)
        self.film("base.mp4", seconds=1)
        self.film("ancha.mp4", seconds=1, chain=",setsar=2")
        folder = self.piece / "video" / "clips"
        ffmpeg("-display_rotation", "90", "-i", folder / "base.mp4", "-c", "copy", folder / "girada.mp4")
        colour = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
        for name, size, untag, tags in (("roja", "160x90", "", ("-colorspace", "bt709", "-color_range", "tv")), ("sin", "1280x720", ",setparams=colorspace=unknown", ())):
            ffmpeg("-f", "lavfi", "-i", f"color=0xC83C28:s={size}:d=0.2:r=30,format=rgb24,{colour}{untag}", "-c:v", "libx264", "-crf", "8", *tags, folder / f"{name}.mp4")
        space = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=color_space", "-of", "csv=p=0", str(folder / "sin.mp4")], capture_output=True, text=True, timeout=60)
        self.assertEqual(space.stdout.strip(), "unknown")
        self.clips(uno={"parts": [[1, 1.4], [3.7, 4]]}, justo={"parts": [[0.0667, 0.2], [1.034, 1.1]]}, estrecha={"parts": [[0, 0.1]], "width": 81},
                   rapida={"file": "clips/rapida.mp4", "parts": [[1, 1.5]]}, variable={"file": "clips/variable.mkv", "parts": [[2, 2.2], [2.9, 3.2]]},
                   impar={"file": "clips/impar.mkv", "parts": [[0.5, 1]]}, girada={"file": "clips/girada.mp4", "parts": [[0, 0.1]]},
                   ancha={"file": "clips/ancha.mp4", "parts": [[0, 0.1]]},
                   roja={"file": "clips/roja.mp4", "parts": [[0, 0.1]]}, sin={"file": "clips/sin.mp4", "parts": [[0, 0.1]]})
        self.write(CARD + SEEN.replace("top:0", "top:60px"), "kit.clip(t,'#v','roja',0,{hold:true})")
        self.passes("stills", "0.5")
        read = lambda name: numbers(self.frames(name) / "%05d.jpg")
        self.assertEqual(read("uno"), [*range(30, 42), *range(111, 120)])
        self.assertEqual(read("justo"), [2, 3, 4, 5, 31, 32])
        self.assertEqual(read("rapida"), list(range(60, 90, 2)))
        self.assertEqual(read("variable"), [30] * 6 + [30] * 3 + [90, 91, 92, 93, 94, 95])
        self.assertEqual(read("impar"), list(range(15, 30)))
        size = lambda name: subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(self.frames(name) / "00000.jpg")],
                                           capture_output=True, text=True, timeout=60).stdout.strip()
        self.assertEqual([size(n) for n in ("uno", "impar", "girada", "estrecha", "ancha")], ["160,90", "161,91", "90,160", "81,46", "320,90"])
        # La hoja de stills pone el cuadro a 784 px desde 8,8: el punto 20,20 de este recorte cae dentro de la imagen.
        sheet = self.tmp / "color.png"
        ffmpeg("-i", self.piece / "video" / "work" / "stills.jpg", "-vf", "crop=100:100:100:220", sheet)
        for what, file in (("extraído", self.frames("roja") / "00000.jpg"), ("sin etiquetas, a 720", self.frames("sin") / "00000.jpg"), ("en pantalla", sheet)):
            with self.subTest(what=what):
                got = pixel(file)
                self.assertTrue(all(abs(a - b) <= 4 for a, b in zip(got, (200, 60, 40))), got)

    def test_files_where_a_seek_lands_after_the_start(self):
        clips = {}
        # En `d.ts` el sonido empieza medio segundo antes que la imagen: los segundos cuentan desde el sonido.
        for name, before, flags in (("a.ts", (), ()), ("b.m2ts", (), ()), ("c.mp4", (), ("-movflags", "frag_keyframe+empty_moov")),
                                    ("d.ts", ("-itsoffset", "-0.5", "-f", "lavfi", "-i", "sine=d=4"), ())):
            self.film(name, before=before, after=("-preset", "medium", "-bf", "3", "-g", "60", *flags))
            clips[name[0]] = {"file": f"clips/{name}", "parts": [[1.01, 1.1], [2.345, 2.6]]}
        self.clips(**clips)
        self.write()
        self.passes("stills", "0.5")
        for name in clips:
            with self.subTest(name=name):
                self.assertEqual(numbers(self.frames(name) / "%05d.jpg"), [15, 16, 17, *range(55, 63)] if name == "d" else [30, 31, 32, *range(70, 78)])

    def test_another_run_that_finished_first(self):
        self.film(seconds=1)
        self.clips(a={"parts": [[0, 0.2]]})
        self.write()
        self.passes("stills", "0.5")
        # Un ffmpeg que, al acabar de sacar los fotogramas, deja puesta la carpeta que ha hecho la otra ejecución.
        other = self.tmp / "otra"
        self.frames("a").rename(other)
        (other / "00000.jpg").write_bytes((other / "00000.jpg").read_bytes() + b"other")
        fake = self.tmp / "bin" / "ffmpeg"
        fake.parent.mkdir()
        fake.write_text(f'#!/bin/sh\n"{shutil.which("ffmpeg")}" "$@" || exit\ncase "$*" in *%05d.jpg) cp -R "{other}" "{self.frames("a")}";; esac\n')
        fake.chmod(0o755)
        self.passes("stills", "0.5", PATH=f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        self.assertTrue((self.frames("a") / "00000.jpg").read_bytes().endswith(b"other"), "ya estaba hecha: se usa")
        self.assertEqual(os.listdir(self.frames("a").parent), ["a"])

    def test_frames_are_kept_until_something_changes(self):
        self.film(seconds=1)
        self.clips(a={"parts": [[0, 0.2]]})
        self.write()
        first = self.frames("a") / "00000.jpg"
        run = lambda: (self.passes("stills", "0.5"), first.stat().st_ino)[1]
        made = run()
        first.write_bytes(first.read_bytes() + b"mark")
        run()
        self.assertTrue(first.read_bytes().endswith(b"mark"), "los mismos datos: no se vuelve a sacar")
        self.clips(a={"parts": [[0.1, 0.3]]})
        run()
        self.assertEqual(numbers(self.frames("a") / "%05d.jpg"), [3, 4, 5, 6, 7, 8], made)
        # Otra toma con el mismo nombre y su huella puesta; y luego, otro ancho.
        self.film(seconds=1, chain=",negate")
        self.clips(a={"parts": [[0.1, 0.3]]})
        run()
        self.assertEqual(numbers(self.frames("a") / "%05d.jpg"), [255 - n for n in range(3, 9)])
        self.film(seconds=1)
        self.clips(a={"parts": [[0.1, 0.3]], "width": 80})
        run()
        self.assertEqual(numbers(self.frames("a") / "%05d.jpg"), [3, 4, 5, 6, 7, 8])
        self.clips(a={"parts": [[0.1, 0.3]], "width": 40})
        run()
        self.assertIn(b"\xff\xc0\x00\x11\x08" + (23).to_bytes(2, "big") + (40).to_bytes(2, "big"), first.read_bytes())  # alto y ancho del JPEG
        # Una sesión cortada deja una carpeta a medias, que nunca pasa por buena; ni la buena si le falta un fotograma.
        left = self.frames("a.4194999.tmp")
        left.mkdir()
        (left / "00000.jpg").write_bytes(b"half")
        alive = self.frames(f"a.{os.getpid()}.tmp")  # la de una ejecución que sigue en marcha no se toca
        alive.mkdir()
        (self.frames("a") / "00003.jpg").unlink()
        run()
        self.assertEqual(numbers(self.frames("a") / "%05d.jpg"), [3, 4, 5, 6, 7, 8])
        self.assertEqual(sorted(os.listdir(self.frames("a").parent)), ["a", alive.name])


@requires(MISSING or NO_FFMPEG)
class Clip(Footage):
    def test_render_shows_the_right_frames(self):
        self.film()
        self.clips(tirada={"parts": [[1, 1.4], [3, 3.3]]})
        self.write(SEEN + NOTICE.format("tirada", ""), "kit.clip(t,'#v','tirada',.2)")
        self.passes("render", GW_VIDEO_WORKERS="3")
        # El primer fotograma del vídeo es el póster, el del segundo 0,5.
        want = [39] + [HIDDEN] * 5 + [*range(30, 42), *range(90, 99)] + [HIDDEN] * 9
        self.assertEqual(numbers(self.piece / "media" / "video.mp4", "crop=160:90:0:0,"), want)

    def test_clip_in_the_page(self):
        self.film(seconds=1)
        self.clips(a={"parts": [[0, 0.2], [0.5, 0.7]]}, b={"parts": [[0, 0.1]]})
        checks = """
const shown = () => [el('v').style.visibility !== 'hidden', Number(el('v').src.match(/(\\d+)\\.jpg$/)[1])];
const go = (t, from, opts) => { kit.clip(t, '#v', 'a', from, opts); return shown(); };
check('every frame, with the times of the engine', () => {
  for (const from of [0, 0.1, 1.2, 7 / 30, 2.0333]) for (let i = 0; i < 12; i++) eq(go((Math.round(from * 30) + i) / 30, from), [true, i], `${from} ${i}`);
});
check('before and after', () => {
  eq(go(0.96, 1), [false, 0]); eq(go(1.4, 1), [false, 11]); eq(go(99, 1), [false, 11]);
  eq(go(1.4, 1, { hold: true }), [true, 11]); eq(go(0.9, 1, { hold: true }), [false, 0], 'hold does not show it early'); eq(go(1.39, 1), [true, 11]);
});
check('out of order', () => unordered((t) => kit.clip(t, el('v'), 'a', 0.5), [0, 0.45, 0.5, 0.6, 0.7, 0.88, 0.9, 1]));
check('errors', () => {
  const bad = (needle, ...args) => throws(() => kit.clip(...args), `clip: ${needle}`);
  bad('t is NaN', NaN, '#v', 'a', 0); bad('from is undefined', 0, '#v', 'a'); bad('from is Infinity', 0, '#v', 'a', Infinity);
  bad('"c" is not a clip of clips.json; there are a, b', 0, '#v', 'c', 0); bad('"toString" is not a clip', 0, '#v', 'toString', 0);
  bad('"#none" finds nothing', 0, '#none', 'a', 0); bad('<div#d> is not an <img>', 0, '#d', 'a', 0);
  bad('there is no option "holds": there is only hold', 0, '#v', 'a', 0, { holds: true }); bad('hold is 1, it is true or false', 0, '#v', 'a', 0, { hold: 1 });
  bad('the options are true', 0, '#v', 'a', 0, true);
});
if (bad.length) throw new Error(bad.join('\\n'));
"""
        self.write(f'{CARD}<div id="stage">{SEEN}<div id="d"></div></div><script>const run=()=>{{{HARNESS}{checks}}};</script>',
                   "if(!window.done){window.done=true;try{run()}catch(e){window.failed=e}}if(window.failed)throw window.failed")
        self.passes("stills", "0.5")
        (self.piece / "video" / "clips.json").unlink()
        self.write(CARD + SEEN, "kit.clip(t,'#v','a',0)")
        self.fails("clip: there is no video/clips.json", "check")

    def test_rule_1_footage_that_ends_leaves_no_gap(self):
        self.film(seconds=2)
        self.clips(toma={"parts": [[0, 0.8]]})
        film = '<img id="v" data-depth="1" data-fill data-soft style="position:absolute;left:0;top:0;width:320px;height:180px">'
        read = '<p data-read data-over style="left:9px;top:9px">Hola</p>'
        move = "kit.layers(t,'#world',[[0,0,0,0,320]]);"
        cut = "kit.scenes(t,[['#world',0,.8]]);"
        needle = 'layers: the data-fill layer <img#v> shows nothing at second {}, when clip "toma" has not started or is over'
        wrong = (("over", film, "kit.clip(t,'#v','toma',0);" + move, "0.8"), ("not started", film, "kit.clip(t,'#v','toma',.2);" + move, "0"),
                 ("the cut comes late", film, "kit.clip(t,'#v','toma',0);" + move + cut.replace(".8", ".95"), "0.8"),
                 ("the other one is hidden", layer("sky", 8, extra="data-fill").replace('style="', 'style="opacity:0;') + film, "kit.clip(t,'#v','toma',0);" + move, "0.8"),
                 ("the other one does not fill", layer("sky", 8) + film, "kit.clip(t,'#v','toma',0);" + move, "0.8"))
        for what, layers, seek, second in wrong:
            with self.subTest(what=what):
                self.write(world(layers) + read, seek)
                self.fails(needle.format(second), "check")
        clip = "kit.clip(t,'#v','toma',0);"
        right = (("hold", film, "kit.clip(t,'#v','toma',0,{hold:true});" + move), ("cut as it ends, scenes last", film, clip + move + cut),
                 ("cut as it ends, scenes first", film, cut + clip + move), ("another one behind", layer("sky", 8, extra="data-fill") + film, clip + move),
                 ("faded out", film, clip + move + "document.getElementById('world').style.opacity=t<.75?1:0;"))
        for what, layers, seek in right:
            with self.subTest(what=what):
                self.write(world(layers) + read, seek)
                self.passes("check")

    def test_the_whole_trailer_is_the_same_in_one_page_and_in_three(self):
        self.film(seconds=2)
        self.clips(toma={"parts": [[0, 1.2]]})
        sky = layer("sky", 8, -40, -40, 400, 260, "data-fill").replace('style="', 'style="background:linear-gradient(90deg,#123,#def);')
        near = layer("near", 0.8, 20, 120, 80, 40).replace('style="', 'style="background:#a40;')
        film = '<img id="v" data-depth="1" data-soft style="position:absolute;left:100px;top:40px;width:160px;height:90px">'
        self.write('<div id="shake" style="position:absolute;left:0;top:0;width:320px;height:180px">' + world(sky + film + near) + "</div>"
                   + '<canvas id="c" data-over style="position:absolute;left:0;top:0;width:320px;height:180px"></canvas>'
                   '<p data-read style="left:9px;top:150px">Hola</p>',
                   "kit.clip(t,'#v','toma',0);kit.light(t,'#near',[[0,0,1],[.2,.5,.2]]);kit.layers(t,'#world',[[0,0,0,0,320],[0,1.2,20,10,280]]);"
                   "kit.push(t,'#shake',[.3,.8]);kit.ambient(t,'#c','rain',{amount:1,wind:.4});")
        prints = []
        for pages in ("1", "3"):
            self.passes("render", GW_VIDEO_WORKERS=pages)
            prints.append(ffmpeg("-i", self.piece / "media" / "video.mp4", "-map", "0:v", "-f", "framemd5", "-").decode().splitlines())
        frames = [line.split(",")[-1] for line in prints[0] if not line.startswith("#")]
        self.assertEqual(len(frames), 36)
        self.assertGreater(len(set(frames)), 30, "la escena no se mueve")
        self.assertEqual(*prints)

    def test_covers_names_the_clip_once(self):
        self.film(seconds=2)
        self.clips(toma={"parts": [[0, 1.2]]})
        self.write(SEEN + '<p id="over" data-read style="left:5px;top:20px">Encima</p>', "kit.clip(t,'#v','toma',0)")
        done = self.run_video("check")
        self.assertIn('p#over paints over clip "toma" at 0.0-1.1 s: put it behind', done.stderr)
        self.assertNotIn(".jpg", done.stderr)
        self.assertIn("1 to fix", done.stderr)
        # El margen que deja object-fit no es imagen.
        self.write(SEEN.replace("height:90px", "height:170px;object-fit:contain;object-position:0 100%")
                   + '<p data-read style="left:5px;top:20px">Encima</p>', "kit.clip(t,'#v','toma',0)")
        self.passes("check")


@requires(MISSING or NO_FFMPEG)
class Rule7(Footage):
    # Con `from` .45, el salto (fotograma 12 del clip) cae en el 26 del vídeo: 0,87 s.
    def setUp(self):
        super().setUp()
        self.film(seconds=2)
        self.clips(espera={"parts": [[0, 0.4], [1, 1.4]]}, entera={"parts": [[0, 0.8]]})

    def scene(self, notice, seek="kit.clip(t,'#v','espera',.45)", css="", duration="1.2"):
        self.write(SEEN.replace('height:90px', f'height:90px;{css}') + '<p data-read style="left:10px;top:150px">Hola</p>' + notice, seek, duration=duration)

    def test_a_jump_needs_its_notice(self):
        needle = 'clip "espera" skips a wait at second 0.87 and nothing on screen says so: add a text with data-read and data-trimmed="espera"'
        good = NOTICE.format("espera", "")
        clip = "kit.clip(t,'#v','espera',.45);"
        show = "document.querySelector('[data-trimmed]').style.visibility=t{}?'':'hidden'"
        for what, notice, seek in (("no notice", "", clip), ("another clip's", NOTICE.format("entera", ""), clip), ("leaves at the jump", good, clip + show.format("<.86")),
                                   ("arrives at the jump", good, clip + show.format(">.86")), ("transparent", NOTICE.format("espera", "opacity:.3"), clip),
                                   ("clipped", NOTICE.format("espera", "clip-path:inset(0 100% 0 0)"), clip),
                                   ("off the frame", NOTICE.format("espera", "left:330px"), clip), ("text off the frame", NOTICE.format("espera", "text-indent:-999px"), clip),
                                   ("clear letters", NOTICE.format("espera", "color:transparent"), clip),
                                   ("under the clip", NOTICE.format("espera", "top:40px;z-index:-1"), clip),
                                   ("under a panel", good + '<div style="position:absolute;left:0;top:100px;width:320px;height:50px;background:#000"></div>', clip)):
            with self.subTest(what=what):
                self.scene(notice, seek)
                self.fails(needle, "check")
        self.scene(good)
        self.passes("check")
        self.scene(good, clip + show.format("<.88"))
        self.passes("check")
        # Encima, algo que deja ver el aviso no lo tapa.
        self.scene(good + '<div style="position:absolute;left:0;top:100px;width:320px;height:50px;background:rgba(0,0,0,.2)"></div>')
        self.passes("check")

    def test_a_jump_is_looked_for_in_the_frames_of_the_video(self):
        for what, second, seek in (("own time", "0.87", "kit.clip(t-.45,'#v','espera',0)"), ("double speed", "0.43", "kit.clip(t*2,'#v','espera',.45)"),
                                   ("from that varies", "0.40", "kit.clip(t,'#v','espera',.2-Math.max(0,t-.2))"), ("last frame", "1.17", "kit.clip(t,'#v','espera',23/30)")):
            with self.subTest(what=what):
                self.scene("", seek)
                self.fails(f'clip "espera" skips a wait at second {second} and', "check")
        # Dos imágenes con el mismo clip: una tiene el aviso cuando salta, y la otra no; escondida, no pide nada.
        two = SEEN.replace('"v"', '"w"').replace("left:0", "left:160px") + NOTICE.format("espera", "")
        seek = "kit.clip(t,'#v','espera',.1);kit.clip(t,'#w','espera',.6);document.querySelector('[data-trimmed]').style.visibility=t<.9?'':'hidden'"
        self.scene(two, seek)
        done = self.run_video("check")
        self.assertIn("skips a wait at second 1.00", done.stderr)
        self.assertNotIn("0.50", done.stderr)
        self.scene(two.replace("width:160px", "opacity:0;width:160px"), seek)
        self.passes("check")

    def test_parts_with_no_wait_between_them(self):
        self.clips(espera={"parts": [[0, 0.4], [0.4, 0.6], [0.63, 0.8]]})
        self.scene("")
        self.passes("check")
        self.clips(espera={"parts": [[0, 0.4], [0.4, 0.6], [0.7, 0.8]]})
        self.scene("", "kit.clip(t,'#v','espera',.45)")
        done = self.run_video("check")
        self.assertIn("skips a wait at second 1.07", done.stderr)
        self.assertNotIn("0.87", done.stderr)

    def test_a_jump_that_is_not_seen_asks_for_nothing(self):
        clip = "kit.clip(t,'#v','espera',.45);"
        for what, seek, css in (("one part", "kit.clip(t,'#v','entera',.2)", ""), ("after the end", "kit.clip(t,'#v','espera',.9)", ""), ("transparent", clip, "opacity:0"),
                                ("out of the frame", clip, "margin-left:-200px"), ("not laid out", clip, "display:none"),
                                ("clipped", clip, "clip-path:inset(0 100% 0 0)"),
                                ("a cut on the jump", clip + "kit.scenes(t,[['#v',0,26/30]])", ""), ("begins at the jump", clip + "kit.scenes(t,[['#v',26/30-1e-6,9]])", "")):
            with self.subTest(what=what):
                self.scene("", seek, css)
                self.passes("check")
        text = '<p data-read style="left:10px;top:150px">Hola</p>'
        for what, body in (("under a panel", SEEN + '<div data-over style="position:absolute;inset:0 0 40px;background:#000"></div>'),
                           ("out of its parent", '<div style="position:absolute;width:100px;height:90px;overflow:hidden">' + SEEN.replace("left:0", "left:120px") + "</div>")):
            with self.subTest(what=what):
                self.write(body + text, clip)
                self.passes("check")
        # El mismo clip dos veces: cada salto cuenta.
        self.scene(NOTICE.format("espera", ""), "kit.clip(t,'#v','espera',t<1.3?.45:1.35);document.querySelector('[data-trimmed]').style.visibility=t<1.3?'':'hidden'", duration="2.4")
        done = self.run_video("check")
        self.assertIn('clip "espera" skips a wait at second 1.77', done.stderr)
        self.assertNotIn("0.87", done.stderr)

    def test_a_notice_is_a_text_of_a_clip(self):
        self.scene('<p data-trimmed="espera" style="left:10px;top:120px">Sin leer</p><p data-read data-trimmed="espera"></p>' + NOTICE.format("otra", "left:200px;width:100px"))
        done = self.run_video("check")
        for needle in ('<p> with data-trimmed="espera" has no data-read: add it', '<p> with data-trimmed="espera" has no text',
                       '<p> with data-trimmed="otra": it is not a clip; there are espera, entera'):
            self.assertIn(needle, done.stderr)


@requires(MISSING or NO_FFMPEG)
class Waits(Footage):
    """El motor espera a cualquier `<img>` que cambie de archivo dentro de `seek`."""

    def test_every_mode_waits_for_a_changed_file(self):
        self.film(seconds=2, size="1280x90")
        ffmpeg("-i", self.piece / "video" / "clips" / "toma.mp4", "-start_number", "0", self.piece / "video" / "f%d.png")
        # Un archivo por fotograma, y un <img> sin archivo al lado. La caja sale del archivo: sin esperar, mide cero.
        self.write('<div style="position:absolute;width:160px;height:90px;overflow:hidden"><img id="w" style="width:160px;height:90px"></div><img id="none"><img src="">'
                   '<p data-read style="left:10px;top:120px">Hola</p>', "document.getElementById('w').src=`f${Math.round(t*30)}.png`")
        self.passes("render", GW_VIDEO_WORKERS="3")
        self.assertEqual(numbers(self.piece / "media" / "video.mp4", "crop=160:90:0:0,"), [15, *range(1, 36)])  # el primero, el póster

    def test_rules_are_judged_with_the_file_in_place(self):
        # La capa mide lo que su imagen: 0 hasta que llega, y entonces tapa el cuadro.
        fill = world('<div data-depth="1" data-fill style="position:absolute;left:0;top:0"><img id="late" style="display:block"></div>')
        self.write(fill, f"document.getElementById('late').src=t>.3?'{png(320, 180)}':'{png(321, 181)}';kit.layers(t,'#world',[[0,0,0,0,320]])")
        self.passes("stills", "0.2,0.5,0.8")
        self.write(fill, f"document.getElementById('late').src=t>.3?'{png(300, 180)}':'{png(321, 181)}';kit.layers(t,'#world',[[0,0,0,0,320]])")
        self.fails("leaves the right of the frame uncovered at second 0.5", "stills", "0.2,0.5")
        # La caja también cambia en ese segundo, y después de layers: se juzga con la de ahora, no con la de antes.
        self.write(world(layer("lay", 1, inner=img("late", 320, 180, "width:320px"))),
                   f"kit.layers(t,'#world',[[0,0,0,0,320]]);const e=document.getElementById('late');e.src=t>.3?'{png(32, 18)}':'{png(320, 180)}';e.style.width=t>.3?'32px':'320px'")
        self.passes("stills", "0.2,0.5,0.1,0.8")

    def test_covers_waits_too(self):
        # Cada vuelta a los fotogramas pide archivos nuevos: los de `covers` no están ya cargados por `check`.
        (self.piece / "video" / "ok.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="90"><rect width="160" height="90"/></svg>')
        self.write('<div id="i"></div><p id="over" data-read style="left:5px;top:20px">Encima</p>',
                   "if(t<window.old)window.turn=(window.turn||0)+1;window.old=t;document.getElementById('i').innerHTML=`<img src=\"ok.svg?${window.turn}-${t}\">`")
        self.fails("p#over paints over ok.svg at 0.0-1.1 s", "check")

    def test_an_image_that_never_arrives(self):
        # El reloj de la página corre cien veces más, para no esperar el plazo entero.
        self.write(CARD + '<img id="i">' + "<script>const real=window.setTimeout;window.setTimeout=(f,ms)=>real(f,ms/100);const i=document.getElementById('i');"
                   "i.decode=()=>i.src?new Promise(()=>{}):Promise.resolve();Object.defineProperty(i,'complete',{get:()=>!i.src})</script>",
                   f"if(t>.3)document.getElementById('i').src='{png(9, 9)}'")
        self.fails("the images of second 0.5 do not arrive: data:image/png", "stills", "0.5")

    def test_files_that_never_settle_or_never_load(self):
        self.write(CARD + '<img id="i">', f"window.n=(window.n||0)+1;if(t>.3)document.getElementById('i').src='{png(9, 9)}#'+window.n")
        self.fails("the images of second 0.5 are not ready after 10 calls to seek", "stills", "0.5")
        self.write(CARD + '<img id="i">', "if(t>.3)document.getElementById('i').src='gone.png'")
        self.fails("not loaded: file:///", "stills", "0.5")
        self.fails("gone.png", "check")
        (self.piece / "video" / "bad.png").write_text("no es una imagen")
        self.write(CARD + '<img id="i">', "if(t>.3)document.getElementById('i').src='bad.png'")
        self.fails("bad.png", "stills", "0.5")
        # Una imagen creada de nuevo en cada fotograma no es una que cambia sin parar.
        (self.piece / "video" / "ok.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>')
        self.write(CARD + '<div id="i"></div>', "document.getElementById('i').innerHTML='<img loading=\"lazy\" src=\"ok.svg\">'")
        self.passes("stills", "0.5,0.8")


if __name__ == "__main__":
    unittest.main()
