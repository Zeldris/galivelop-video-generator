"""Las piezas de tráiler (GVV-32, `trailer.js`): `layers`, `push` y sus reglas. Cada página prueba muchas cosas a la vez."""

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


@requires(MISSING or NO_FFMPEG)
class Trailer(Case):
    def page(self, body, checks, size=(320, 180)):
        script = f"<script>const run = () => {{{HARNESS}{TRAILER}{checks}\nif (bad.length) throw new Error(bad.join('\\n'));}};</script>"
        self.write(f'<div id="stage">{body}</div>{script}', "if (!window.done) { window.done = true; run(); }")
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

    def test_an_image_loaded_late_is_judged_when_it_arrives(self):
        def scene(w):
            self.write(world(layer("lay", 1, inner=img("late", 320, 180, "width:320px"))),
                       f"if (t > 0) document.getElementById('late').src = '{png(w, 18)}'; kit.layers(t, '#world', [[0,0,0,0,320]])")
        scene(32)
        self.fails("is enlarged 10.00 times its pixels at second 0.5", "stills", "0.5")
        scene(320)
        self.passes("stills", "0.5")

    def test_a_broken_rule_fails_the_check(self):
        self.write(world(layer("sky", 1, 0, 0, 320, 180, "data-fill")) + '<p data-read style="left:9px;top:9px">Hola</p>',
                   "kit.layers(t, '#world', [[0,0,0,0,320],[0.5,0,100,0,320]])")
        self.fails("layers: the data-fill layer <div#sky> leaves the right of the frame uncovered at second 0.5", "check")


if __name__ == "__main__":
    unittest.main()
