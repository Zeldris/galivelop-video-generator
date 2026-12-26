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
                + world(box("twin", 40, 30, 20, 10), "cam"))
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
check('a hidden scene is left alone', () => {
  const at = () => { kit.camera(2, '#cam', stops); const r = rect('twin'); const w = 320 * 20 / r[2]; return [40 - r[0] * w / 320, 30 - r[1] * w / 320, w]; };
  el('world').style.display = 'none'; move(2); eq(el('far').style.transform, '');
  el('world').style.display = ''; move(2); near(rect('far'), seen(...at(2), 3), 'shown again', 0.05);
});
""")

    def test_layers_errors(self):
        body = (world(layer("a", 1)) + world(layer("b", 1) + '<p class="x y">hola</p>', "nodepth")
                + "".join(world(layer(f"d{i}", v), f"bad{i}") for i, v in enumerate(["", "0", "-1", "abc", "Infinity"]))
                + world("<style></style>", "empty") + world(layer("n", 0.5) + layer("m", 2), "through"))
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
                        'style="position:absolute;left:0;top:0;width:320px;height:180px;object-fit:cover">', "c"))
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
                + one("later", "")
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
check('unknown natural size', () => {
  const late = new Image(); late.style.width = '320px'; el('laterl').append(late);
  go('later')(); late.src = el('a').src + '#late'; eq(late.complete && late.naturalWidth > 0, false, 'still loading'); go('later', 100)();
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
                + world(box("turned", 40, 30, 20, 10, "transform:rotate(30deg);translate:4px;scale:1"), "tw"))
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
check('over layers, on the layer itself', () => {
  kit.layers(0, '#deep', still(20, 10, 240)); const base = rect('lay');
  kit.push(1, '#lay', [1]); near(rect('lay'), around(base, 1.04), '', 0.01);
  kit.layers(0, '#deep', still(20, 10, 240)); kit.push(3, '#lay', [1]); near(rect('lay'), base, '', 0.01);
});
check('an element that is not the frame, inside a moved parent', () => {
  go(1, '#small'); near(rect('small'), around([200, 100, 40, 20], 1.04), 'centred on the frame', 0.01);
  kit.camera(0, '#outer', still(20, 10, 160)); const base = rect('child');
  go(1, '#child'); near(rect('child'), around(base, 1.04), 'under camera', 0.01);
});
check('a transform of its own, rotated and translated', () => {
  go(0, '#turned'); const base = rect('turned'); go(1, '#turned'); near(rect('turned'), around(base, 1.04), '', 0.01);
});
check('hidden', () => { el('plain').style.display = 'none'; go(1); eq(el('plain').style.scale, ''); el('plain').style.display = ''; });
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

    def test_a_broken_rule_fails_the_check(self):
        self.write(world(layer("sky", 1, 0, 0, 320, 180, "data-fill")) + '<p data-read style="left:9px;top:9px">Hola</p>',
                   "kit.layers(t, '#world', [[0,0,0,0,320],[0.5,0,100,0,320]])")
        self.fails("layers: the data-fill layer <div#sky> leaves the right of the frame uncovered at second 0.5", "check")


if __name__ == "__main__":
    unittest.main()
