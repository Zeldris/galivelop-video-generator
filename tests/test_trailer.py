"""Las piezas de tráiler (GVV-32, `trailer.js`): `layers`, `push`, `ambient`, `light` y sus reglas. Cada página prueba muchas cosas a la vez."""

import base64
import struct
import unittest
import zlib

from media_tools import requires
from test_diagram import HARNESS, box
from test_video_skill import MISSING, NO_FFMPEG, Case


def png(w, h):
    """Un PNG gris de `w`×`h` píxeles, como `data:`: sus píxeles naturales los sabe la prueba."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\0" + b"\x80" * w for _ in range(h))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(data).decode()


def img(name, w, h, css="", extra=""):
    return f'<img id="{name}" src="{png(w, h)}" style="position:absolute;left:0;top:0;{css}" {extra}>'


def layer(name, depth, x=0, y=0, w=320, h=180, extra="", inner=""):
    return (f'<div id="{name}" data-depth="{depth}" {extra} style="position:absolute;left:{x}px;top:{y}px;'
            f'width:{w}px;height:{h}px">{inner}</div>')


def world(content, name="world", css="width:320px;height:180px"):
    return f'<div id="{name}" style="position:absolute;left:0;top:0;{css}">{content}</div>'


# Cómo se ve un punto del mundo en una capa, medido en la página: se lee la esquina de la caja ya transformada.
TRAILER = """
const rect = (id) => { const r = el(id).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; };
const still = (x, y, w) => [[0, 0, x, y, w]];
// The browser rewrites a style attribute the first time a script touches it: done now, so that states compare as text.
for (const e of document.querySelectorAll('[style]')) e.style.cssText = e.style.cssText;
"""

# Lo que hay pintado en un lienzo: su huella, la opacidad media (de una franja de filas, si se pide) y los perfiles por columna y fila.
PIXELS = """
const KINDS = ['dust', 'fog', 'rain', 'sparks'];
const data = (id) => { const c = el(id); return c.getContext('2d').getImageData(0, 0, c.width, c.height).data; };
const print = (id) => { let h = 7; for (const v of new Uint32Array(data(id).buffer)) h = Math.imul(h ^ v, 16777619) ^ (h >>> 15); return h >>> 0; };
const mean = (id, a = 0, b = 1) => {
  const [d, w, h] = [data(id), el(id).width, el(id).height]; let [sum, n] = [0, 0];
  for (let i = Math.floor(a * h) * w * 4 + 3; i < Math.floor(b * h) * w * 4; i += 4) { sum += d[i]; n++; } return sum / n / 255;
};
const profile = (id, rows) => {
  const [d, w, h] = [data(id), el(id).width, el(id).height]; const out = new Array(rows ? h : w).fill(0);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) out[rows ? j : i] += d[(j * w + i) * 4 + 3]; return out;
};
// How many pixels b is moved from a, at most `far`: the shift that leaves the least difference.
const shift = (a, b, far = 14) => {
  let best = [Infinity, 0];
  for (let s = -far; s <= far; s++) { let e = 0; for (let i = far; i < a.length - far; i++) e += (b[i + s] - a[i]) ** 2; if (e < best[0]) best = [e, s]; } return best[1];
};
const over = (got, floor, what) => { if (!(got > floor)) throw new Error(`${what}: ${got} is not above ${floor}`); };
const air = (t, kind, opts, id = 'c') => kit.ambient(t, '#' + id, kind, opts);
"""


def canvas(name, css="width:320px;height:180px"):
    return f'<canvas id="{name}" style="position:absolute;left:0;top:0;{css}"></canvas>'


@requires(MISSING or NO_FFMPEG)
class Trailer(Case):
    def page(self, body, checks, size=(320, 180)):
        script = f"<script>const run = () => {{{HARNESS}{TRAILER}{checks}\nif (bad.length) throw new Error(bad.join('\\n'));}};</script>"
        self.write(f'<div id="stage">{body}</div>{script}', "if (!window.done) { window.done = true; try { run(); } catch (e) { window.failed = e; } } if (window.failed) throw window.failed;")
        file = self.piece / "video" / "index.html"
        w, h = size
        file.write_text(file.read_text(encoding="utf-8").replace('content="320x180"', f'content="{w}x{h}"')
                        .replace("width:320px;height:180px;overflow", f"width:{w}px;height:{h}px;overflow"), encoding="utf-8")
        self.passes("stills", "0.5")

    def test_layers_follow_the_formula_and_the_camera(self):
        body = (world(layer("near", 0.75, 40, 30, 20, 10) + layer("one", 1, 40, 30, 20, 10) + layer("far", 3, 40, 30, 20, 10)
                      + layer("sky", 1e9, 40, 30, 20, 10) + layer("big", 2, -100, -50, 600, 300)
                      + '<svg id="drawing" data-depth="1" width="20" height="10" style="position:absolute;left:40.5px;top:30px"></svg>')
                + world(box("twin", 40, 30, 20, 10), "cam")
                + world("".join(f'<div id="{name}" data-depth="3" style="position:absolute;width:20px;height:10px;{css}"></div>' for name, css in (
                    ("margin", "left:10%;top:0;margin:9.5px"), ("right", "right:30px;bottom:20px;padding:0"), ("auto", ""),
                    ("rtl", "margin:3px;direction:rtl"))), "placed", "width:310px;height:170px;border:5px solid;direction:rtl"))
        self.page(body, """
const stops = [[0, 1, 0, 0, 320], [1, 2, 100, 40, 160], [4, 0, 0, 0, 640], [5, 1, 60, 60, 640.5]];
const move = (t, ease) => kit.layers(t, '#world', stops, ease);
// (q·d − X) / (D + d − 1) from the centre of the frame, in both axes.
const seen = (x, y, w, d, p = [40, 30]) => {
  const D = w / 320, X = x + w / 2 - 160, Y = y + (w * 180 / 320) / 2 - 90;
  return [160 + ((p[0] - 160) * d - X) / (D + d - 1), 90 + ((p[1] - 90) * d - Y) / (D + d - 1), 20 * d / (D + d - 1), 10 * d / (D + d - 1)];
};
check('whole frame: as drawn', () => {
  move(0);
  for (const id of ['near', 'one', 'far', 'sky']) near(rect(id), [40, 30, 20, 10], id, 0.01);
  near(rect('big'), [-100, -50, 600, 300], 'big', 0.01);
});
check('depths below, at and above 1', () => {
  move(3);
  for (const [id, d] of [['near', 0.75], ['one', 1], ['far', 3]]) near(rect(id), seen(100, 40, 160, d), id, 0.05);
  near(rect('sky'), [40 - (100 + 80 - 160) / 1e9, 30, 20, 10], 'the sky does not move', 0.01);
});
check('depth 1 is the camera, in every frame and with another ease', () => {
  for (const ease of [undefined, (v) => v]) for (const t of [-1, 0, 0.5, 1, 1.3, 2, 2.9, 3, 4, 4.5, 5, 5.5, 9]) {
    move(t, ease); kit.camera(t === 4 ? 4.000001 : t, '#cam', stops, ease);
    near(rect('one'), rect('twin'), `second ${t}`, 0.01);
    near(rect('drawing').slice(1), rect('twin').slice(1), `svg at ${t}`, 0.05);
  }
});
check('before the first stop it shows the first one', () => {
  kit.layers(-5, '#world', [[2, 1, 100, 40, 160], [3, 1, 0, 0, 320]]); near(rect('far'), seen(100, 40, 160, 3), '', 0.05);
});
check('one stop', () => { kit.layers(7, '#world', still(10, 20, 200)); near(rect('near'), seen(10, 20, 200, 0.75), '', 0.05); });
check('element and list', () => {
  kit.layers(0, el('world'), still(10, 20, 200)); near(rect('far'), seen(10, 20, 200, 3), '', 0.05);
  kit.layers(0, [el('world')], still(0, 0, 320)); near(rect('far'), [40, 30, 20, 10], '', 0.05);
});
check('out of order', () => unordered((t) => move(t), [0, 1, 1.7, 2.5, 3, 4, 5.4, 9]));
check('1: a scene hidden by kit.scenes gets the same transform', () => {
  move(2); const shown = state();
  el('world').style.display = 'none'; move(0); move(2); eq(el('world').style.display, 'none', 'still hidden');
  el('world').style.display = ''; eq(state(), shown);
});
check('hidden by a style sheet: left alone', () => {
  const sheet = document.createElement('style'); sheet.textContent = '#world{display:none}'; document.head.append(sheet);
  move(2); eq(el('far').style.transform, ''); sheet.remove();
});
check('a layer placed by its margin, from the right, inside a border or in right-to-left', () => {
  for (const id of ['margin', 'right', 'auto', 'rtl']) {
    kit.layers(0, '#placed', still(0, 0, 320)); const [x, y] = rect(id);
    kit.layers(0, '#placed', still(100, 40, 160)); near(rect(id), seen(100, 40, 160, 3, [x, y]), id, 0.05);
  }
});
""")

    def test_layers_errors(self):
        body = (world(layer("a", 1)) + world(layer("b", 1) + '<p class="x y">hola</p>', "nodepth")
                + "".join(world(layer(f"d{i}", v), f"bad{i}") for i, v in enumerate(["", "0", "-1", "abc", "Infinity"]))
                + world("<style></style>", "empty") + world(layer("n", 0.5) + layer("m", 2), "through")
                + '<style>#o1{scale:.5}#o2{translate:-50%}#o3{rotate:3deg}</style>' + "".join(world(layer(f"o{i}", 1, extra="data-fill"), f"own{i}") for i in (1, 2, 3))
                + '<svg id="drawn" style="position:absolute"><g data-depth="1"></g></svg>' + '<div id="static">' + layer("st", 1) + "</div>"
                + world('<div id="flow" data-depth="1"></div>', "flowing")
                + world(layer("l1", 1, inner='<b id="lost" data-fill></b>'), "losing") + world(layer("l2", 1, inner='<b id="deep" data-depth="2"></b>'), "sinking"))
        self.page(body, """
const go = (stops, sel = '#world', t = 1) => () => kit.layers(t, sel, stops);
check('selector', () => { throws(go(still(0, 0, 320), '#nope'), 'layers: "#nope" finds nothing'); throws(go(still(0, 0, 320), '#empty'), 'layers: <div#empty> has no layers'); });
check('stops', () => {
  throws(go([]), 'layers: stops is empty');
  throws(go(undefined), 'layers: stops is empty or not a list');
  throws(go([[0, 1, 0, 0]]), 'layers: stop 0 is not [from, dur, x, y, width]');
  throws(go([[0, 1, 0, 0, 320], [1, NaN, 0, 0, 160]]), 'layers: dur of stop 1 is NaN');
  throws(go([[0, 1, 0, 0, 320], [1, -1, 0, 0, 160]]), 'layers: dur of stop 1 is -1, it cannot be negative');
  throws(go([[0, 1, Infinity, 0, 320]]), 'layers: x of stop 0 is Infinity');
  throws(go(still(0, 0, 0)), 'layers: width of stop 0 is 0');
  throws(go(still(0, 0, 320), '#world', NaN), 'layers: t is NaN');
});
check('children', () => {
  throws(go(still(0, 0, 320), '#nodepth'), 'layers: child 2 <p.x.y> has no data-depth');
  ['', '0', '-1', 'abc', 'Infinity'].forEach((v, i) => throws(go(still(0, 0, 320), `#bad${i}`), `layers: data-depth "${v}" of child 1 <div#d${i}> is not`));
});
// Only what can be measured is accepted.
const whole = (sel) => go(still(0, 0, 320), sel);
check('6: an SVG world', () => throws(whole('#drawn'), 'layers: the world <svg#drawn> is not an HTML element: use a <div>, with each layer in its own <svg>'));
check('9: a static world', () => throws(whole('#static'), 'layers: the world <div#static> has position: static'));
check('8: a static layer', () => throws(whole('#flowing'), 'layers: child 1 <div#flow> has position: static: a layer is position: absolute'));
['scale', 'translate', 'rotate'].forEach((p, i) => check(`11: a layer with its own ${p}`, () => {
  throws(whole(`#own${i + 1}`), `layers: child 1 <div#o${i + 1}> has its own ${p}: put it on an element inside the layer`);
}));
check('data-fill and data-depth only on a layer', () => {
  throws(go(still(0, 0, 320), '#losing'), 'layers: <b#lost> has data-depth or data-fill but is not a direct child of <div#losing>');
  throws(go(still(0, 0, 320), '#sinking'), 'layers: <b#deep> has data-depth');
});
check('rule 3: the camera does not go through a layer', () => {
  throws(go(still(0, 0, 192), '#through', 2.5), 'layers: the camera goes through child 1 <div#n> at second 2.5');
  go(still(0, 0, 195), '#through')();
});
""")

    def test_rule_1_fill_covers_the_frame(self):
        body = (world(layer("sky", 4, -40, -20, 400, 220, "data-fill"), "w")
                + world(layer("small", 1, 0, 0, 300, 180, "data-fill"), "s")
                + world(layer("free", 1, 100, 50, 30, 30), "f")
                + world(f'<img id="pic" data-depth="1" data-fill data-soft src="{png(90, 90)}" '
                        'style="position:absolute;left:0;top:0;width:320px;height:180px;object-fit:contain">', "p")
                + world(f'<img id="cov" data-depth="1" data-fill src="{png(320, 320)}" '
                        'style="position:absolute;left:0;top:0;width:320px;height:180px;object-fit:cover">', "c")
                + f'<div id="scene" style="position:absolute;width:320px;height:180px">{world(layer("full", 1, extra="data-fill"), "held")}</div>'
                + world(layer("wide", 1, -100, -100, 520, 380, "data-fill"), "tilted")
                + "".join(world(f'<img id="{name}" data-depth="1" data-fill src="{png(320, 180)}" style="position:absolute;left:0;top:0;'
                                f'width:320px;height:180px;object-fit:none;object-position:{at}">', f"{name}_")
                          for name, at in (("calc", "right 100px top 0"), ("back", "calc(50% + 0.2px) calc(100% - 0px)"))))
        self.page(body, """
check('covered at every moment', () => { for (const t of [0, 1, 2]) kit.layers(t, '#w', [[0, 1, 0, 0, 320], [1, 1, 20, 5, 200]]); kit.layers(0, '#c', still(0, 0, 320)); });
check('the camera shows its edge', () => {
  throws(() => kit.layers(2.25, '#w', [[0, 1, 0, 0, 320], [1, 1, 400, 0, 320]]), 'layers: the data-fill layer <div#sky> leaves the right of the frame uncovered at second 2.25');
  throws(() => kit.layers(0, '#w', still(-400, -400, 320)), 'leaves the left, top of the frame');
  throws(() => kit.layers(0, '#w', still(0, 400, 320)), 'leaves the bottom of the frame');
});
check('a layer smaller than the frame', () => throws(() => kit.layers(0, '#s', still(0, 0, 320)), 'leaves the right of the frame'));
check('without data-fill it may be small', () => kit.layers(0, '#f', still(900, 900, 320)));
check('the picture, not only its box', () => throws(() => kit.layers(0, '#p', still(0, 0, 320)), '<img#pic> leaves the left, right of the frame'));
check('5: what moves the scene uncovers the frame', () => {
  const go = (t, opts) => () => { kit.show(t, '#scene', 1, 9, opts); kit.layers(t, '#held', still(0, 0, 320)); };
  throws(go(1.1), '<div#full> leaves the top of the frame uncovered at second 1.1: make it larger, or keep still what holds the world (kit.show');
  go(1.1, { y: 0 })(); go(3)(); go(0.5)();
  el('scene').style.transform = 'scale(0)'; el('scene').style.visibility = ''; throws(() => kit.layers(3, '#held', still(0, 0, 320)), '<div#full> leaves');
});
check('5: a tilted world', () => {
  const go = (deg) => () => { el('tilted').style.transform = `rotate(${deg}deg)`; kit.layers(0, '#tilted', still(0, 0, 320)); };
  go(10)(); go(90)(); el('wide').style.top = '-20px'; throws(go(10), '<div#wide> leaves the top of the frame'); go(0)();
});
check('5: a push does not count', () => {
  el('scene').style.transform = ''; kit.push(1, '#held', [1]); kit.layers(1, '#held', still(0, 0, 320)); near(rect('full'), [-6.4, -3.6, 332.8, 187.2], 'pushed', 0.01);
});
check('10: calc() in object-position', () => {
  throws(() => kit.layers(0, '#calc_', still(0, 0, 320)), '<img#calc> leaves the right of the frame'); kit.layers(0, '#back_', still(0, 0, 320));
});
check('not checked while hidden', () => {
  el('s').style.display = 'none'; kit.layers(0, '#s', still(0, 0, 320));
  el('s').style.display = ''; el('s').style.visibility = 'hidden'; kit.layers(0, '#s', still(0, 0, 320));
});
""")

    def test_rule_2_no_blurry_drawings(self):
        def one(name, image, depth=1):
            return world(layer(f"{name}l", depth, inner=image), name)

        body = (one("fill", img("a", 320, 180, "width:320px;height:180px"))
                + one("half", img("b", 160, 90, "width:320px;height:180px"))
                + one("soft", img("c", 160, 90, "width:320px;height:180px", "data-soft"))
                + world(layer("softl", 1, extra="data-soft", inner=img("c2", 160, 90, "width:320px")), "softlayer")
                + one("contain", img("d", 100, 180, "width:320px;height:180px;object-fit:contain"))
                + one("cover", img("e", 100, 180, "width:320px;height:180px;object-fit:cover"))
                + one("none", img("f", 10, 10, "width:320px;height:180px;object-fit:none"))
                + one("down", img("g", 10, 10, "width:320px;height:180px;object-fit:scale-down"))
                + one("stretch", img("h", 320, 100, "width:320px;height:180px"))
                + one("inner", img("i", 320, 180, "width:320px;transform:scale(1.5)"))
                + one("padded", img("j", 100, 100, "width:100px;height:100px;padding:100px"))
                + world(f'<img id="self" data-depth="1" src="{png(160, 90)}" style="position:absolute;width:320px">', "self_")
                + one("pushed", img("q", 320, 180, "width:384px"))
                + one("vector", '<img id="v" style="width:320px" src="data:image/svg+xml,'
                      '%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2210%22 height=%2210%22/%3E">'))
        self.page(body, """
const go = (name, w = 320, t = 1.5) => () => kit.layers(t, '#' + name, still(0, 0, w));
check('at its own pixels and up to 1.25', () => { go('fill')(); go('fill', 256)(); });
check('the camera closes in', () => throws(go('fill', 250), 'layers: <img#a> data:image/png;base64,'));
check('message', () => throws(go('half'), 'is enlarged 2.00 times its pixels at second 1.5'));
check('data-soft', () => { go('soft')(); go('softlayer')(); });
check('object-fit', () => {
  go('contain')(); go('none')(); go('down')();
  throws(go('cover'), 'enlarged 3.20'); throws(go('stretch'), 'enlarged 1.80'); throws(go('none', 200), 'enlarged 1.60');
});
check('a transform inside the layer counts', () => throws(go('inner'), 'enlarged 1.50'));
check('padding is not picture', () => go('padded')());
check('the layer is the image', () => throws(go('self_'), '<img#self>'));
check('2: a push does not count, of this frame or an earlier one', () => {
  for (const t of [1.033, 1, 3]) { go('pushed')(); kit.push(t, '#q', [1], { amount: 0.08 }); go('pushed')(); }
});
check('not checked while hidden', () => { el('halfl').style.visibility = 'hidden'; go('half')(); el('halfl').style.visibility = ''; });
check('vectors do not blur', () => go('vector', 100)());
""")

    def test_vertical_frame(self):
        body = world(layer("near", 0.5, 20, 200, 20, 10) + layer("far", 2, 20, 200, 20, 10)
                     + layer("back", 3, -40, -40, 260, 400, "data-fill"), css="width:180px;height:320px")
        self.page(body, """
check('measured', () => {
  kit.layers(0, '#world', still(40, 100, 135));
  // D = 0.75, X = 40 + 67.5 - 90 = 17.5, Y = 100 + 120 - 160 = 60
  near(rect('near').slice(0, 2), [90 + (-70 * 0.5 - 17.5) / 0.25, 160 + (40 * 0.5 - 60) / 0.25], 'near', 0.01);
  near(rect('far').slice(0, 2), [90 + (-70 * 2 - 17.5) / 1.75, 160 + (40 * 2 - 60) / 1.75], 'far', 0.01);
});
check('push around the real centre', () => {
  kit.layers(0, '#world', still(0, 0, 180));
  kit.push(1, '#world', [1], { amount: 0.08 });
  near(rect('near'), [90 + (20 - 90) * 1.08, 160 + (200 - 160) * 1.08, 21.6, 10.8], '', 0.01);
});
""", size=(180, 320))

    def test_push(self):
        body = (world(box("mark", 40, 30, 20, 10), "plain") + world(box("in", 40, 30, 20, 10), "cam")
                + world(layer("lay", 0.5, 40, 30, 20, 10), "deep") + box("small", 200, 100, 40, 20)
                + world(box("child", 40, 30, 20, 10), "outer")
                + world(box("turned", 40, 30, 20, 10, "transform:rotate(30deg) translate(4px);rotate:9deg;border:2px solid"), "tw", "rotate:20deg;width:200px;height:90px")
                + '<style>.c{translate:-50% -50%}.z{scale:1.1}</style>' + box("sheet", 160, 90, 100, 50).replace("<div", '<div class="c"')
                + box("zoomed", 9, 9).replace("<div", '<div class="z"') + box("inline", 160, 90, 100, 50, "translate:-50% -50%")
                + '<svg style="position:absolute"><g id="g"><path d="M0 0H9"/></g></svg>'
                + '<div id="flowing"></div>'
                + f'<div id="s1" style="position:absolute;width:320px;height:180px">{world(layer("l1", 2, 40, 30, 20, 10), "w1")}</div>'
                + f'<div id="s2" style="position:absolute;width:320px;height:180px">{world(layer("l2", 2, 40, 30, 20, 10), "w2")}</div>')
        self.page(body, """
const around = ([x, y, w, h], a) => [160 + (x - 160) * a, 90 + (y - 90) * a, w * a, h * a];
const go = (t, sel = '#plain', opts) => kit.push(t, sel, [1, 2], opts);
check('in at once, back softly, one direction', () => {
  go(0.99); near(rect('mark'), [40, 30, 20, 10]);
  go(1); near(rect('mark'), around([40, 30, 20, 10], 1.04), 'default amount', 0.01);
  go(1.2); near(rect('mark'), around([40, 30, 20, 10], 1.005), 'default dur 0.4', 0.01);
  let last = Infinity;
  for (let t = 1; t < 1.45; t += 0.02) { go(t); const w = rect('mark')[2]; if (w > last + 1e-6 || w < 20 - 1e-6) throw new Error(`width ${w} at ${t}`); last = w; }
  go(1.4); near(rect('mark'), [40, 30, 20, 10]); eq(el('plain').getAttribute('style').includes('scale'), false, 'nothing left');
  go(2, '#plain', { amount: 0.08, dur: 0.2 }); near(rect('mark'), around([40, 30, 20, 10], 1.08), '', 0.01);
});
check('no accumulation', () => { for (let i = 0; i < 5; i++) go(1); near(rect('mark'), around([40, 30, 20, 10], 1.04), '', 0.01); });
check('over camera', () => {
  const frame = (t) => { kit.camera(t, '#cam', still(20, 10, 160)); go(t, '#cam'); };
  kit.camera(1, '#cam', still(20, 10, 160)); const base = rect('in');
  frame(1); near(rect('in'), around(base, 1.04), '', 0.01);
  frame(1.7); near(rect('in'), base, '', 0.01);
});
check('over layers: the world, not a layer', () => {
  kit.layers(0, '#deep', still(20, 10, 240)); const base = rect('lay');
  go(1, '#deep'); near(rect('lay'), around(base, 1.04), '', 0.01);
  kit.layers(0, '#deep', still(20, 10, 240)); near(rect('lay'), around(base, 1.04), 'the other order', 0.01); go(0, '#deep');
  throws(() => go(1, '#lay'), 'push: <div#lay> is a layer: push its world, or an element inside the layer');
});
check('one inside another', () => {
  for (const [a, b] of [['#outer', '#child'], ['#child', '#outer']]) {
    go(0, a); go(0, b); const base = rect('child'); go(1, a); go(1, b); near(rect('child'), around(base, 1.04 ** 2), a, 0.01); go(0, a); go(0, b);
  }
});
check('an element that is not the frame, inside a moved parent', () => {
  go(1, '#small'); near(rect('small'), around([200, 100, 40, 20], 1.04), 'centred on the frame', 0.01);
  kit.camera(0, '#outer', still(20, 10, 160)); const base = rect('child');
  go(1, '#child'); near(rect('child'), around(base, 1.04), 'under camera', 0.01);
});
check('a transform of its own, rotated and translated', () => {
  go(0, '#turned'); const base = rect('turned'); go(1, '#turned'); near(rect('turned'), around(base, 1.04), '', 0.01);
});
check('1: before or after kit.scenes, in any order of frames', () => {
  const cuts = [['#s1', 0, 2], ['#s2', 2, 9]], times = [0, 2, 1, 2.1, 1.9, 5, 1.1];
  const move = (t) => {
    for (const i of [1, 2]) { kit.layers(t, `#w${i}`, [[0, 1, 0, 0, 320], [1, 2, 80, 45, 160]]); kit.push(t, `#w${i}`, [1, 2]); }
    kit.push(t, '#s2', [2]);
  };
  const first = (t) => { kit.scenes(t, cuts); move(t); return state(); }, last = (t) => { move(t); kit.scenes(t, cuts); return state(); };
  const want = times.map(first);
  times.forEach((t, i) => eq(last(t), want[i], `second ${t}`));
  unordered(last, times); unordered(first, times);
});
check('3: no frame of a hit is lost', () => {
  for (const bpm of [100, 97]) {
    const hits = Array.from({ length: 50 }, (_, i) => i * 60 / bpm);
    for (let f = 0; f < 900; f++) {
      kit.push(f / 30, '#plain', hits, { dur: 60 / bpm });
      const want = 1 + 0.04 * (1 - (f * bpm % 1800) / 1800) ** 3;
      near([Number(el('plain').style.scale) || 1], [want], `${bpm} bpm, frame ${f}`, 1e-5);
    }
  }
  kit.push(36 / 30, '#plain', [0.8, 1.2]); eq(el('plain').style.scale, '1.04', 'the reviewed case');
});
for (const [sel, name, p] of [['#sheet', 'div#sheet.c', 'translate'], ['#inline', 'div#inline', 'translate'], ['#zoomed', 'div#zoomed.z', 'scale']]) {
  check(`4: ${sel} has its own ${p}`, () => {
    for (const t of [0, 1, 2]) throws(() => go(t, sel), `push: <${name}> has its own ${p}: wrap it in an element and push that one`);
  });
}
check('4: and keeps it', () => near(rect('inline'), [110, 65, 100, 50]));
check('7: not an HTML element', () => throws(() => go(1, '#g'), 'push: <g#g> is not an HTML element: push the element that holds its <svg>'));
check('in the flow, on a hit or not', () => {
  for (const position of ['static', 'relative', 'sticky']) {
    el('flowing').style.position = position;
    for (const t of [0, 1]) throws(() => go(t, '#flowing'), `push: <div#flowing> has position: ${position}: make it position: absolute`);
  }
  el('flowing').style.position = 'fixed'; go(1, '#flowing');
});
check('4: written by the scene over a push', () => {
  go(1, '#small'); el('small').style.scale = '1.1'; throws(() => go(1, '#small'), 'push: <div#small> has its own scale');
  el('small').removeAttribute('style'); el('small').style.cssText = 'position:absolute;left:200px;top:100px;width:40px;height:20px'; go(1, '#small');
  near(rect('small'), around([200, 100, 40, 20], 1.04), '', 0.01);
});
check('out of order', () => unordered((t) => { kit.camera(t, '#cam', [[0, 1, 0, 0, 320], [1, 2, 20, 10, 160]]); go(t, '#cam'); go(t, '#small'); }, [0, 0.9, 1, 1.1, 1.3, 1.4, 2, 2.2, 5]));
check('errors', () => {
  throws(() => go(1, '#nope'), 'push: "#nope" finds nothing');
  throws(() => go(1, '#plain', { amount: 0.081 }), 'push: amount is 0.081, it goes from 0 to 0.08');
  throws(() => go(1, '#plain', { amount: -0.01 }), 'push: amount is -0.01');
  throws(() => go(1, '#plain', { amount: NaN }), 'push: amount is NaN');
  throws(() => go(1, '#plain', { dur: 0.19 }), 'push: dur is 0.19, it lasts 0.2 s or more');
  throws(() => go(1, '#plain', { dur: -1 }), 'push: dur is -1');
  throws(() => go(1, '#plain', { dur: NaN }), 'push: dur is NaN');
  throws(() => go(NaN), 'push: t is NaN');
  throws(() => kit.push(1, '#plain', []), 'push: hits is empty');
  throws(() => kit.push(1, '#plain', 1), 'push: hits is empty or not a list');
  throws(() => kit.push(1, '#plain', [1, NaN]), 'push: hit 1 is NaN');
  throws(() => kit.push(1, '#plain', [2, 1]), 'push: hits are not in order');
  throws(() => kit.push(9, '#plain', [1, 1.3]), 'push: the hits at 1 and 1.3 overlap');
  throws(() => kit.push(9, '#plain', [1, 1]), 'overlap');
  kit.push(9, '#plain', [0.8, 1.2]);
});
""")

    def test_ambient_pixels(self):
        body = canvas("c") + canvas("d") + canvas("big", "width:960px;height:540px") + canvas("tall", "width:180px;height:320px")
        self.page(body, PIXELS + """
const times = [0, 0.4, 7.3, 2, 100, 3.1];
for (const kind of KINDS) {
  check(`${kind}: out of order`, () => {
    const seen = times.map((t) => { air(t, kind); return print('c'); });
    eq(new Set(seen).size, times.length, 'every second is different');
    for (const i of [3, 0, 5, 1, 4, 2, 0]) { air(times[i], kind); eq(print('c'), seen[i], `second ${times[i]}`); }
    el('c').getContext('2d').fillRect(0, 0, 99, 99); air(2, kind); eq(print('c'), seen[3], 'over something drawn');
    air(2, kind, {}, 'd'); eq(print('d'), seen[3], 'another canvas');
  });
  check(`${kind}: every option changes it`, () => {
    const all = [{}, { seed: 2 }, { seed: 1.5 }, { seed: -1 }, { wind: 0.5 }, { wind: -0.5 }, { amount: 0.6 }, { color: 'red' }].map((o) => { air(2, kind, o); return print('c'); });
    eq(new Set(all).size, all.length); air(2, kind, { amount: 0.5, wind: 0, color: undefined, seed: 1, from: 0, to: Infinity }); eq(print('c'), all[0], 'the defaults');
  });
  check(`${kind}: amount`, () => {
    air(2, kind, { amount: 0 }); eq(mean('c'), 0); let last = 0;
    for (const amount of [0.25, 0.5, 1]) { air(2, kind, { amount }); over(mean('c'), last, `amount ${amount}`); last = mean('c'); }
  });
  check(`${kind}: its colour`, () => {
    for (const color of ['rgb(0 0 255)', 'hsl(240 100% 50%)', '#00f', 'color(srgb 0 0 1)']) {
      air(2, kind, { color }); const sum = [0, 0, 0]; data('c').forEach((v, i, d) => { if (i % 4 < 3) sum[i % 4] += v * d[i - (i % 4) + 3]; });
      over(sum[2], 1.4 * sum[0], color); over(sum[2], 1.4 * sum[1], color);
    }
    air(2, kind, { color: '#fff' }); const full = mean('c'); air(2, kind, { color: 'rgb(255 255 255 / 50%)' }); near([mean('c') / full], [0.5], 'half transparent', 0.08);
    air(2, kind, { color: 'transparent' }); eq(mean('c'), 0);
  });
  check(`${kind}: no flash, and not filling up`, () => {
    const at = (t) => { air(t, kind, { amount: 1, wind: 0.4 }); return mean('c'); };
    const run = Array.from({ length: 75 }, (_, f) => at(f / 30)), usual = run.reduce((a, b) => a + b) / run.length;
    run.forEach((v, f) => { if (f) over(0.0015 + usual * 0.05, Math.abs(v - run[f - 1]), `jump at frame ${f}`); });
    for (const t of [0, 0.03, 20, 61]) { over(at(t), usual * 0.6, `second ${t}`); over(usual * 1.6, at(t), `second ${t}`); }
  });
  check(`${kind}: the same at another size`, () => {
    air(2, kind, { amount: 1 }); const small = [mean('c'), profile('c').map((v) => v / 180)];
    air(2, kind, { amount: 1 }, 'big'); near([mean('big') / small[0]], [1], 'mean', 0.12);
    const wide = profile('big'), column = small[1].map((_, i) => (wide[3 * i] + wide[3 * i + 1] + wide[3 * i + 2]) / 1620);
    const m = small[1].reduce((a, b) => a + b) / 320; let [xy, xx, yy] = [0, 0, 0];
    small[1].forEach((v, i) => { xy += (v - m) * (column[i] - m); xx += (v - m) ** 2; yy += (column[i] - m) ** 2; }); over(xy / Math.sqrt(xx * yy), 0.9, 'the same places');
  });
  check(`${kind}: vertical`, () => { air(2, kind, {}, 'tall'); eq([el('tall').width, el('tall').height], [180, 320]); over(mean('tall', 0.5), 0, 'something'); });
}
// Fog has no points to follow: how far its slopes move, pixel by pixel, in a fifth of a second.
const drift = (wind) => {
  air(3, 'fog', { amount: 1, wind }, 'big'); const a = data('big'); air(3.2, 'fog', { amount: 1, wind }, 'big'); const b = data('big'); let [xy, xx] = [0, 0];
  for (let at = 3 + 960 * 270 * 4; at < a.length; at += 16) { if (at % 3840 < 60 || at % 3840 > 3780) continue; const slope = (a[at + 48] - a[at - 48]) / 24; xy -= slope * (b[at] - a[at]); xx += slope ** 2; } return xy / xx;
};
check('wind carries the fog', () => { const [left, still, right] = [-1, 0, 1].map(drift); over(right, 3, 'to the right'); over(-left, 3, 'to the left'); over(Math.min(right, -left) / 4, Math.abs(still), 'still air'); });
check('wind carries dust and sparks', () => {
  for (const [kind, dt] of [['dust', 0.4], ['sparks', 0.15]]) {
    const moved = (wind) => [1, 2, 3, 4].reduce((sum, t) => { air(t, kind, { amount: 1, wind }, 'big'); const a = profile('big'); air(t + dt, kind, { amount: 1, wind }, 'big'); return sum + shift(a, profile('big'), 60); }, 0);
    const [left, still, right] = [-1, 0, 1].map(moved);
    over(right, 12, `${kind} to the right`); over(-left, 12, `${kind} to the left`); over(Math.min(right, -left) / 2, Math.abs(still), `${kind} in still air`);
  }
});
check('wind leans the rain', () => {
  const lean = (wind) => { air(2, 'rain', { amount: 1, wind }, 'big'); const d = data('big'); let [xy, yy] = [0, 0];
    for (let j = 1; j < 539; j++) for (let i = 1; i < 959; i++) { const at = (j * 960 + i) * 4 + 3, x = d[at + 4] - d[at - 4], y = d[at + 3840] - d[at - 3840]; xy += x * y; yy += x * x; } return -xy / yy; };
  over(lean(0.6), 0.05, 'to the right'); over(-lean(-0.6), 0.05, 'to the left'); near([lean(0)], [0], 'straight', 0.01);
});
check('fog lies low, sparks rise, rain falls', () => {
  air(2, 'fog', {}); over(mean('c', 0.67), 2 * mean('c', 0, 0.33), 'fog');
  let [up, down] = [0, 0];
  for (const t of [1, 2, 3, 4, 5, 6]) {
    air(t, 'sparks', { amount: 1 }, 'big'); const a = profile('big', true); air(t + 0.05, 'sparks', { amount: 1 }, 'big'); up += shift(a, profile('big', true), 40);
    air(t, 'rain', { amount: 1 }, 'big'); const b = profile('big', true); air(t + 0.015, 'rain', { amount: 1 }, 'big'); down += shift(b, profile('big', true), 40);
  }
  over(-up, 3, 'sparks'); over(down, 20, 'rain');
});
check('no mote pops', () => {
  air(0, 'dust', { amount: 1 }); let last = data('c');
  for (let f = 1; f < 300; f++) { air(f / 30, 'dust', { amount: 1 }); const now = data('c'); let most = 0; for (let i = 3; i < now.length; i += 4) most = Math.max(most, Math.abs(now[i] - last[i])); over(50, most, `frame ${f}`); last = now; }
});
check('no spark pops when it is born or dies', () => {
  // Steps so short that none has time to move: in them, dozens are born and die.
  let last, worst = 0;
  for (let f = 0; f < 400; f++) { air(3 + f / 1000, 'sparks', { amount: 1 }); const now = data('c'); if (last) for (let i = 3; i < now.length; i += 4) worst = Math.max(worst, Math.abs(now[i] - last[i])); last = now; }
  over(45, worst, 'the largest change');
});
""")

    def test_ambient_is_the_same_in_two_pages(self):
        def prints(times):
            self.write('<div id="stage">' + canvas("c") + f"""</div><script>const run = () => {{{HARNESS}{PIXELS}
throw new Error('PRINTS ' + JSON.stringify({times}.map((t) => [t, KINDS.map((k) => {{ air(t, k, {{ wind: 0.3 }}); return print('c'); }})]).sort((a, b) => a[0] - b[0])) + ' END');}};</script>""", "run()")
            done = self.run_video("stills", "0.5")
            self.assertIn("PRINTS [[0,[", done.stderr)
            return done.stderr.split("PRINTS ")[1].split(" END")[0]
        self.assertEqual(prints("[0, 1.5, 9]"), prints("[9, 0, 4, 1.5].filter((t) => t !== 4)"))

    def test_ambient_canvas_and_window(self):
        body = (canvas("c") + '<div style="position:absolute;transform:scale(.5) rotate(9deg)">' + canvas("scaled", "width:200px;height:100px;padding:10px;border:5px solid;transform:scale(3)")
                + canvas("boxed", "width:200px;height:100px;padding:10px;box-sizing:border-box") + "</div>" + canvas("fraction", "width:100.6px;height:50.4px")
                + canvas("flat", "width:0;height:50px") + '<canvas id="plain" width="90" height="40"></canvas>'
                + "".join(f'<canvas id="{name}" width="90" height="160" style="position:absolute;{css}"></canvas>' for name, css in (
                    ("wide", "width:33.3%"), ("high", "height:50%"), ("inset", "inset:0"), ("ratio", "width:90px;aspect-ratio:2/1")))
                + "".join(f'<div id="s{i}" style="position:absolute">{canvas(f"k{i}")}</div>' for i in (1, 2))
                + "<style>.gone{display:none}</style>" + canvas("sheet").replace("<canvas", '<canvas class="gone"') + canvas("gl") + "<p id='text'>hola</p>")
        self.page(body, PIXELS + """
const size = (id) => [el(id).width, el(id).height];
check('its size is that of its box, before transforms', () => {
  for (const [id, want] of [['c', [320, 180]], ['scaled', [200, 100]], ['boxed', [180, 80]], ['fraction', [101, 50]], ['ratio', [90, 45]]]) { air(1, 'fog', {}, id); air(2, 'fog', {}, id); eq(size(id), want, id); over(mean(id), 0, id); }
  air(1, 'fog', {}, 'flat');
  el('c').style.width = '200px'; air(1, 'dust'); eq(size('c'), [200, 180]); el('c').style.width = '320px'; air(1, 'dust'); eq(size('c'), [320, 180]);
});
check('it neither resets the canvas nor leaves its state touched', () => {
  const g = el('c').getContext('2d'), read = () => [g.globalAlpha, g.fillStyle, g.lineWidth, g.globalCompositeOperation, g.filter, g.imageSmoothingEnabled, String(g.getTransform())];
  for (const kind of KINDS) {
    air(2, kind); const want = print('c');
    Object.assign(g, { globalAlpha: 0.2, fillStyle: '#123456', lineWidth: 7, globalCompositeOperation: 'xor', filter: 'blur(3px)', imageSmoothingEnabled: false, shadowColor: 'red', shadowBlur: 4 }); g.setTransform(2, 0, 0, 2, 9, 9);
    const before = read(); air(2, kind); eq(read(), before, kind); eq(print('c'), want, `${kind} with a state of the scene`);
    g.reset();
  }
});
check('from and to', () => {
  for (const kind of KINDS) {
    const at = (t, o) => { air(t, kind, o); return mean('c'); }, full = at(3);
    const part = (t, o) => at(t, o) / at(t);
    eq([at(0.99, { from: 1 }), at(1, { from: 1 }), at(3, { to: 3 }), at(9, { to: 3 }), at(-1)], [0, 0, 0, 0, 0], `${kind} outside`);
    eq([at(3, { from: 1 }), at(3, { to: 3.5 }), at(3, { from: 2.5, to: 3.5 })], [full, full, full], `${kind} inside`);
    near([part(1.25, { from: 1 }), part(2.75, { to: 3 })], [0.5, 0.5], `${kind} halfway`, 0.12);
    over(part(1.4, { from: 1 }), part(1.1, { from: 1 }), kind); over(part(2.6, { to: 3 }), part(2.9, { to: 3 }), kind);
    eq(at(0, { from: 0, to: 9 }), at(0), `${kind}: from 0 opens with it there`); over(at(0), 0, kind); eq(at(0, { from: -2 }), at(0), 'and from before');
    over(part(1.2, { from: 1, to: 1.4 }), 0, 'a window shorter than its fades');
  }
});
check('before or after kit.scenes, in any order of frames', () => {
  const cuts = [['#s1', 0, 2], ['#s2', 2, 9]], times = [0, 2, 1, 2.1, 1.9, 5, 1.1];
  const draw = (t) => { air(t, 'rain', {}, 'k1'); air(t, 'fog', {}, 'k2'); }, shown = (t) => print(t < 2 ? 'k1' : 'k2');
  const first = (t) => { kit.scenes(t, cuts); draw(t); return shown(t); }, last = (t) => { draw(t); kit.scenes(t, cuts); return shown(t); };
  const want = times.map(first); el('k1').width = el('k2').width = 1; eq(times.map(last), want, 'called before'); eq(times.map(first).reverse(), [...times].reverse().map(last));
  eq([el('s1').style.display, el('s2').style.display], ['', 'none'], 'scenes still rules'); el('s1').style.display = '';
});
check('hidden by a style sheet: skipped, and right when it shows', () => { air(1, 'dust', {}, 'sheet'); eq(size('sheet'), [300, 150]); el('sheet').className = ''; air(1, 'dust', {}, 'sheet'); air(1, 'dust'); eq(print('sheet'), print('c')); });
check('element, list and several', () => { air(1, 'dust'); const want = print('c'); kit.ambient(1, el('k1'), 'dust'); kit.ambient(1, [el('k2')], 'dust'); eq([print('k1'), print('k2')], [want, want]); air(2, 'dust'); kit.ambient(1, '#c, #k1', 'dust'); eq([print('c'), print('k1')], [want, want]); });
check('it does not touch the page', () => { air(1, 'dust'); const before = state(); for (const kind of KINDS) air(2, kind); eq(state(), before); });
check('errors', () => {
  const go = (opts, kind = 'dust', sel = '#c', t = 1) => () => kit.ambient(t, sel, kind, opts);
  throws(go({}, 'dust', '#nope'), 'ambient: "#nope" finds nothing');
  throws(go({}, 'dust', '#text'), 'ambient: <p#text> is not a <canvas>: lay one over the scene');
  el('gl').getContext('bitmaprenderer'); throws(go({}, 'dust', '#gl'), 'ambient: <canvas#gl> is already used with another kind of context');
  for (const id of ['plain', 'wide', 'high', 'inset']) for (const again of [1, 2]) throws(go({}, 'dust', `#${id}`), `ambient: the size of <canvas#${id}> comes from its own pixels: give it both width and height in CSS`);
  throws(go({}, 'snow'), 'ambient: kind is "snow", it is one of dust, fog, rain, sparks');
  throws(go({}, 'toString'), 'ambient: kind is "toString"'); throws(() => kit.ambient(1, '#c'), 'ambient: kind is undefined');
  throws(go({ speed: 2 }), 'ambient: there is no option "speed": they are amount, wind, color, seed, from and to');
  throws(go(null), 'ambient: the options are null'); throws(go(0.5), 'ambient: the options are 0.5, not {');
  throws(go({}, 'dust', '#c', NaN), 'ambient: t is NaN');
  for (const name of ['amount', 'wind', 'seed', 'from', 'to']) throws(go({ [name]: NaN }), `ambient: ${name} is NaN, not a finite number`);
  throws(go({ amount: '1' }), 'ambient: amount is 1, not a finite number'); throws(go({ from: Infinity }), 'ambient: from is Infinity');
  throws(go({ amount: 1.1 }), 'ambient: amount is 1.1, it goes from 0 to 1'); throws(go({ amount: -0.1 }), 'ambient: amount is -0.1');
  throws(go({ wind: 1.1 }), 'ambient: wind is 1.1, it goes from -1 (left) to 1 (right)'); throws(go({ wind: -2 }), 'ambient: wind is -2');
  throws(go({ from: 3, to: 3 }), 'ambient: from is 3 and to is 3: it ends after it starts'); throws(go({ from: 4, to: 3 }), 'ambient: from is 4 and to is 3'); throws(go({ to: 0 }), 'ambient: from is 0 and to is 0');
  for (const color of ['blueish', '', 'inherit', 'var(--x)', '#12']) throws(go({ color }), `ambient: color is "${color}", not a CSS colour`);
  throws(go({ color: null }), 'ambient: color is null, not a CSS colour'); throws(go({ color: 0 }), 'ambient: color is 0');
  throws(go({ color: 'nope', from: 5 }), 'ambient: color is "nope"'); throws(go({ color: 'nope' }, 'fog', '#flat'), 'ambient: color is "nope"');
  for (const color of ['#000', '#fff', 'black', 'white', 'currentcolor']) go({ color })();
});
""")

    def test_light(self):
        body = box("lamp", 0, 0) + box("a", 0, 0).replace("<div", '<div class="l"') + box("b", 0, 0).replace("<div", '<div class="l"')
        self.page(body, """
const stops = [[1, 0, 0.2], [2, 1, 1], [3, 0.35, 0.4], [5, 2, 0]];
const at = (t, list = stops) => { kit.light(t, '#lamp', list); return Number(el('lamp').style.opacity); };
check('it walks the stops', () => {
  near([-1, 1, 2, 2.25, 2.5, 3, 3.175, 3.35, 4, 5, 6, 7, 99].map((t) => at(t)), [0.2, 0.2, 0.2, 0.2 + 0.8 * 0.0625, 0.6, 1, 0.7, 0.4, 0.4, 0.4, 0.2, 0, 0], '', 1e-9);
});
check('one stop, and the dur of the first is ignored', () => { eq([at(0, [[0, 0, 0.3]]), at(9, [[0, 0.1, 0.3]])], [0.3, 0.3]); near([at(1.5, [[0, 9, 0], [1, 1, 1]])], [0.5], '', 1e-9); });
check('several, an element and a list', () => {
  kit.light(0, '.l', [[0, 0, 0.3]]); eq([el('a').style.opacity, el('b').style.opacity], ['0.3', '0.3']);
  kit.light(0, el('a'), [[0, 0, 1]]); kit.light(0, [el('b')], [[0, 0, 0]]); eq([el('a').style.opacity, el('b').style.opacity], ['1', '0']);
});
check('out of order', () => unordered((t) => at(t), [0, 1, 2, 2.3, 2.9, 3, 3.2, 4, 5.5, 8]));
check('a dur of 0.35 that comes from a subtraction', () => at(5, [[0, 0, 0], [4, 4.35 - 4, 1], [4.35, 0.35, 0]]));
check('errors', () => {
  const go = (list, sel = '#lamp', t = 1) => () => kit.light(t, sel, list);
  throws(go(stops, '#nope'), 'light: "#nope" finds nothing'); throws(go(stops, '#lamp', NaN), 'light: t is NaN');
  throws(go([]), 'light: stops is empty'); throws(go(undefined), 'light: stops is empty or not a list'); throws(go('no'), 'light: stops is empty or not a list');
  throws(go([[0, 0]]), 'light: stop 0 is not [from, dur, opacity]'); throws(go([[0, 0, 1], 3]), 'light: stop 1 is not [from, dur, opacity]');
  throws(go([[0, 0, 1], [NaN, 1, 1]]), 'light: from of stop 1 is NaN'); throws(go([[0, NaN, 1]]), 'light: dur of stop 0 is NaN'); throws(go([[0, 0, 1], [1, 1, NaN]]), 'light: opacity of stop 1 is NaN');
  throws(go([[0, -1, 1]]), 'light: dur of stop 0 is -1, it cannot be negative');
  throws(go([[0, 0, 1.1]]), 'light: opacity of stop 0 is 1.1, it goes from 0 to 1'); throws(go([[0, 0, 1], [1, 1, -0.1]]), 'light: opacity of stop 1 is -0.1');
  throws(go([[0, 0, 1], [1, 1, 0], [3, 0.34, 1]]), 'light: dur of stop 2 is 0.34: a change of light lasts 0.35 s or more'); throws(go([[0, 0, 1], [9, 0, 0]]), 'light: dur of stop 1 is 0:');
  throws(go([[0, 0, 1], [1, 1, 0], [1.5, 1, 1]]), 'light: stop 2 starts at 1.5, before the previous one ends at 2');
  throws(go([[2, 0, 1], [1, 1, 0]]), 'light: stops are not in order: stop 1 at 1 comes after 2');
});
""")

    def test_an_image_loaded_late_is_judged_when_it_arrives(self):
        def scene(w):
            self.write(world(layer("lay", 1, inner=img("late", 320, 180, "width:320px"))),
                       f"if (t > 0) document.getElementById('late').src = '{png(w, 18)}'; kit.layers(t, '#world', [[0,0,0,0,320]])")
        scene(32)
        self.fails("is enlarged 10.00 times its pixels at second 0.5", "stills", "0.5")
        scene(320)
        self.passes("stills", "0.5")
        # El aviso sale también en `check`, que antes solo juzgaba la última imagen que llegaba.
        self.write(world(layer("lay", 1, inner=img("late", 320, 180, "width:320px"))) + '<p data-read data-over style="left:9px;top:9px">Hola</p>',
                   f"document.getElementById('late').src = t > .4 && t < .6 ? '{png(32, 18)}' : '{png(320, 180)}'; kit.layers(t, '#world', [[0,0,0,0,320]])")
        self.fails("is enlarged 10.00 times its pixels at second 0.5", "check")

    def test_a_broken_rule_fails_the_check(self):
        self.write(world(layer("sky", 1, 0, 0, 320, 180, "data-fill")) + '<p data-read style="left:9px;top:9px">Hola</p>',
                   "kit.layers(t, '#world', [[0,0,0,0,320],[0.5,0,100,0,320]])")
        self.fails("layers: the data-fill layer <div#sky> leaves the right of the frame uncovered at second 0.5", "check")


if __name__ == "__main__":
    unittest.main()
