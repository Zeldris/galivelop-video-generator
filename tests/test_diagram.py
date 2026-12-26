"""Los esquemas y datos animados (GVV-31, `diagram.js`): cada página prueba muchas cosas a la vez y falla con la lista."""

import json
import unittest

from media_tools import requires
from test_video_skill import MISSING, NO_FFMPEG, Case

# Lo que usan las comprobaciones de la página: se ejecutan en el primer `seek` y lanzan juntos todos los fallos.
HARNESS = """
const bad = [];
const check = (name, fn) => { try { fn(); } catch (e) { bad.push(`${name}: ${e.message}`); } };
const eq = (got, want, what = '') => { if (JSON.stringify(got) !== JSON.stringify(want)) throw new Error(`${what} got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); };
const near = (got, want, what = '', tol = 0.6) => { if (got.length !== want.length || got.some((v, i) => !(Math.abs(v - want[i]) <= tol))) throw new Error(`${what} got [${got.map((v) => +v.toFixed(2))}], want [${want}]`); };
const throws = (fn, needle) => { try { fn(); } catch (e) { if (e.message.includes(needle)) return; throw new Error(`threw "${e.message}", want "${needle}"`); } throw new Error(`did not throw "${needle}"`); };
const el = (id) => document.getElementById(id);
const nums = (id) => (el(id).getAttribute('d').match(/-?[0-9.]+(e-?[0-9]+)?/g) || []).map(Number);
const d = (id) => el(id).getAttribute('d');
const mid = (id) => { const r = el(id).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
// The same `frame` asked in order and then shuffled leaves the same DOM.
// Declarations and attributes sorted: the order they were first written in paints nothing.
const state = () => [...el('stage').querySelectorAll('*')].map((e) => [e.localName, e.textContent,
  [...e.attributes].map((a) => `${a.name}=${a.name === 'style' ? a.value.split(';').map((v) => v.trim()).sort().join(';') : a.value}`).sort()]);
const unordered = (frame, times) => {
  const seen = times.map((t) => { frame(t); return state(); });
  for (const i of times.map((_, j) => (j * 5 + 3) % times.length).concat([...times.keys()].reverse())) {
    frame(times[i]);
    eq(state(), seen[i], `frame ${times[i]} out of order`);
  }
};
"""


def box(name, x, y, w=20, h=20, extra=""):
    return f'<div id="{name}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}"></div>'


def svg(content, attrs="", name="s"):
    return (f'<svg id="{name}" width="320" height="180" {attrs} style="position:absolute;left:0;top:0;overflow:visible">'
            f"{content}</svg>")


def path(name, d="", extra=""):
    return f'<path id="{name}" d="{d}" fill="none" stroke="#000" stroke-width="2" {extra}/>'


@requires(MISSING or NO_FFMPEG)
class Diagram(Case):
    def page(self, body, checks):
        script = f"<script>const run = () => {{{HARNESS}{checks}\nif (bad.length) throw new Error(bad.join('\\n'));}};</script>"
        self.write(f'<div id="stage">{body}</div>{script}', "if (!window.done) { window.done = true; run(); }")
        self.passes("stills", "0.5")

    def test_time_draw_each_and_num(self):
        shapes = ('<line id="l" x1="0" y1="0" x2="50" y2="0"/><circle id="c" r="9"/><rect id="r" width="9" height="9"/>'
                  '<ellipse id="e" rx="9" ry="5"/><polygon id="pg" points="0,0 9,0 9,9"/><polyline id="pl" points="0,0 9,9"/>'
                  '<g id="g"></g>')
        dashed = (path("own", "M0 0H9", 'stroke-dasharray="4 4"') + path("css", "M0 0H9", 'class="dash"')
                  + path("inline", "M0 0H9", 'style="stroke-dasharray:3"')
                  + path("fixed", "M0 0H9", 'vector-effect="non-scaling-stroke"'))
        body = ("<style>.dash{stroke-dasharray:2 2}</style>" + svg(shapes + path("p", "M0 9H90") + dashed)
                + '<i class="n">a</i><i class="n">b</i><i class="n">c</i><span id="count"></span>')
        self.page(body, """
const dash = (id) => { const s = el(id).style; return [s.visibility, s.strokeDasharray, s.strokeDashoffset]; };
check('draw through time', () => {
  kit.draw(0.5, '#p', 1, 2); eq(dash('p')[0], 'hidden', 'before from');
  kit.draw(1, '#p', 1, 2); eq(dash('p')[0], 'hidden', 'at from');
  kit.draw(2, '#p', 1, 2); eq(dash('p'), ['', '1, 2', '0.5'], 'half'); eq(el('p').getAttribute('pathLength'), '1');
  kit.draw(3, '#p', 1, 2); eq(dash('p'), ['', '', ''], 'end leaves no dash');
  kit.draw(99, '#p', 1, 2); eq(dash('p'), ['', '', ''], 'after');
  kit.draw(1.5, '#p', 1, 2, { ease: (v) => v }); eq(dash('p')[2], '0.75', 'ease');
});
check('draw dur 0', () => {
  kit.draw(0.9, '#p', 1, 0); eq(dash('p')[0], 'hidden');
  kit.draw(1, '#p', 1, 0); eq(dash('p'), ['', '', '']);
});
check('draw every shape, element and list', () => {
  kit.draw(1, '#l, #c, #r, #e, #pg, #pl', 0, 2); eq(dash('pl')[2], '0.5');
  kit.draw(1, el('l'), 0, 4); kit.draw(1, [el('c')], 0, 4); eq([dash('l')[2], dash('c')[2]], ['0.9375', '0.9375']);
});
check('draw out of order', () => unordered((t) => kit.draw(t, '#p', 1, 2), [0, 1, 1.2, 2, 2.9, 3, 4]));
check('draw errors', () => {
  throws(() => kit.draw(1, '#nope', 0, 1), 'draw: "#nope" finds nothing');
  throws(() => kit.draw(1, [], 0, 1), 'draw: the element list finds nothing');
  throws(() => kit.draw(1, null, 0, 1), 'finds nothing');
  throws(() => kit.draw(1, '#g', 0, 1), 'draw: <g> is not an SVG');
  throws(() => kit.draw(1, '#count', 0, 1), 'draw: <span> is not an SVG');
  for (const id of ['#own', '#css', '#inline']) {
    throws(() => kit.draw(1, id, 0, 2), 'draw: the element has its own stroke-dasharray');
    throws(() => kit.draw(3, id, 0, 2), 'its own stroke-dasharray');
  }
  throws(() => kit.draw(NaN, '#p', 0, 1), 'draw: t is NaN');
  throws(() => kit.draw(1, '#p', Infinity, 1), 'draw: from is Infinity');
  throws(() => kit.draw(1, '#p', 0, NaN), 'draw: dur is NaN');
  throws(() => kit.draw(1, '#p', 0), 'draw: dur is undefined');
  throws(() => kit.draw(1, '#p', 0, -1), 'draw: dur is -1');
});
check('non-scaling-stroke is rejected: the dash would be traced at another pace', () => {
  for (const t of [0, 1, 3]) throws(() => kit.draw(t, '#fixed', 0, 2), 'draw: the element has vector-effect="non-scaling-stroke"');
});
check('each', () => {
  const got = [];
  kit.each(5, '.n', 1, 0.5, (t, e, from, i) => got.push([t, e.textContent, from, i]));
  eq(got, [[5, 'a', 1, 0], [5, 'b', 1.5, 1], [5, 'c', 2, 2]]);
  const one = []; kit.each(0, el('p'), 2, 1, (t, e, from) => one.push([e.id, from])); eq(one, [['p', 2]]);
  const list = []; kit.each(0, document.querySelectorAll('.n'), 0, -1, (t, e, from) => list.push(from)); eq(list, [0, -1, -2]);
  throws(() => kit.each(0, '.nope', 0, 1, () => {}), 'each: ".nope" finds nothing');
  throws(() => kit.each(0, '.n', NaN, 1, () => {}), 'each: from is NaN');
  throws(() => kit.each(0, '.n', 0, Infinity, () => {}), 'each: step is Infinity');
});
check('num', () => {
  eq([kit.num('es', 2)(0.6), kit.num('en', 2)(0.6), kit.num('es', 0)(2.4), kit.num('en', 1)(-3)], ['0,60', '0.60', '2', '-3.0']);
  eq(kit.num('es', 2)(-0.001), '0,00', 'no negative zero');
  kit.count(9, '#count', 0, 1, 0, 0.6, kit.num('es', 2)); eq(el('count').textContent, '0,60');
  throws(() => kit.num('zz', 2), 'num: "zz" is not a language');
  throws(() => kit.num('e_', 2), 'num: "e_" is not a language');
  for (const n of [-1, 1.5, NaN, undefined]) throws(() => kit.num('es', n), 'num: decimals is');
  throws(() => kit.num('es', 2)(NaN), 'num: the value is NaN');
});
""")

    def test_link(self):
        world = (box("a", 20, 40) + box("b", 120, 40) + box("c", 20, 130) + box("over", 30, 50)
                 + box("same", 20, 40) + box("gone", 200, 40, extra="display:none")
                 + box("beside", 50, 40) + box("under", 20, 70) + box("dot", 0, 0, 6, 6)
                 + svg(path("ab") + path("own", "", 'stroke-dasharray="1"') + '<line id="ln"/>'
                       + path("fixed", "", 'style="vector-effect:non-scaling-stroke"')))
        body = (f'<div id="world" style="position:absolute;width:320px;height:180px">{world}</div>'
                + svg(path("out"), name="outside") + svg(path("vb"), 'viewBox="0 0 640 360"', "scaled")
                + '<svg id="off" style="display:none">' + path("hid") + "</svg>")
        self.page(body, """
const run1 = (opts, t = 9, from = 'a', to = 'b', id = 'ab') => kit.link(t, '#' + id, '#' + from, '#' + to, 1, 2, opts);
check('facing sides', () => {
  run1(); near(nums('ab'), [48, 50, 112, 50], 'right to left');
  run1({}, 9, 'b', 'a'); near(nums('ab'), [112, 50, 48, 50], 'left to right');
  run1({}, 9, 'a', 'c'); near(nums('ab'), [30, 68, 30, 122], 'down');
  run1({}, 9, 'c', 'a'); near(nums('ab'), [30, 122, 30, 68], 'up');
  run1({ gap: 0, sides: ['top', 'bottom'] }); near(nums('ab'), [30, 40, 130, 60], 'chosen sides');
});
check('bend', () => {
  run1({ bend: 10 }); near(nums('ab'), [48, 50, 80, 30, 112, 50]);
  near([el('ab').getPointAtLength(el('ab').getTotalLength() / 2).y], [40], 'the middle passes bend away');
  eq(d('ab').includes('Q'), true);
});
check('traced through time, dur 0 and out of order', () => {
  run1({}, 0); eq(el('ab').style.visibility, 'hidden');
  run1({}, 2); eq([el('ab').style.visibility, el('ab').style.strokeDashoffset], ['', '0.5']);
  run1({}, 3); eq(el('ab').style.strokeDasharray, '');
  kit.link(1, '#ab', '#a', '#b', 1, 0); eq([el('ab').style.visibility, el('ab').style.strokeDasharray], ['', '']);
  unordered((t) => run1({ bend: 5 }, t), [0, 1.5, 2, 3, 4]);
});
check('follows what moves', () => {
  el('b').style.transform = 'translate(20px, 0)'; run1(); near(nums('ab'), [48, 50, 132, 50]); el('b').style.transform = '';
});
check('camera zoom and viewBox', () => {
  run1(); run1({}, 9, 'a', 'b', 'out'); run1({}, 9, 'a', 'b', 'vb');
  near(nums('vb'), [88, 100, 232, 100], 'viewBox units: the gap too is in them');
  kit.camera(9, '#world', [[0, 1, 10, 20, 160]]);
  run1(); near(nums('ab'), [48, 50, 112, 50], 'same layer: unchanged by the zoom');
  run1({}, 9, 'a', 'b', 'out'); near(nums('out'), [68, 60, 212, 60], 'outside the layer: on screen');
  run1({}, 9, 'a', 'b', 'vb'); near(nums('vb'), [128, 120, 432, 120], 'viewBox and zoom');
  el('world').style.transform = '';
});
check('overlap and not laid out', () => {
  throws(() => run1({}, 9, 'a', 'over'), 'link: the two elements overlap');
  throws(() => run1({}, 9, 'a', 'same'), 'link: the two elements overlap');
  run1({ sides: ['left', 'right'] }, 9, 'a', 'same'); near(nums('ab'), [12, 50, 48, 50], 'sides given');
  run1({}, 0, 'a', 'over'); eq(el('ab').style.visibility, 'hidden', 'nothing to measure yet');
  run1({}, 9, 'a', 'gone'); eq(el('ab').style.visibility, 'hidden', 'display none');
  run1({}, 9, 'a', 'b', 'hid'); eq(el('hid').style.visibility, 'hidden', 'svg display none');
});
check('closer than twice the gap', () => {
  const close = 'link: a and b are 10 apart, less than twice the gap (8)';
  throws(() => run1({}, 9, 'a', 'beside'), close);
  throws(() => run1({ bend: 20 }, 9, 'beside', 'a'), close);
  throws(() => run1({}, 9, 'a', 'under'), close);
  throws(() => run1({ sides: ['bottom', 'top'] }, 9, 'a', 'under'), close);
  throws(() => run1({ gap: 6 }, 9, 'a', 'beside'), 'less than twice the gap (6)');
  run1({ gap: 5 }, 9, 'a', 'beside'); near(nums('ab'), [45, 50, 45, 50], 'exactly twice the gap');
  run1({ sides: ['top', 'top'] }, 9, 'a', 'beside'); near(nums('ab'), [30, 32, 60, 32], 'sides that do not face');
});
check('along a link with no line hides, without an error', () => {
  const both = (end) => (t) => { kit.link(t, '#ab', '#a', '#' + end, 2, 1); kit.along(t, '#dot', '#ab', 1, 4); };
  for (const [end, t] of [['b', 1.5], ['gone', 3], ['b', 0]]) { both(end)(t); eq(el('dot').style.visibility, 'hidden', `${end} at ${t}`); }
  both('b')(3); eq(el('dot').style.visibility, '', 'once there is a line');
  unordered(both('b'), [0, 1.5, 2.5, 3, 4, 6]);
  el('ab').removeAttribute('d'); kit.along(3, '#dot', '#ab', 1, 4); eq(el('dot').style.visibility, 'hidden', 'no d at all');
});
check('errors', () => {
  throws(() => run1({}, 9, 'a', 'b', 'fixed'), 'link: the element has vector-effect="non-scaling-stroke"');
  throws(() => run1({}, 9, 'a', 'b', 'nope'), 'link: "#nope" finds nothing');
  throws(() => run1({}, 9, 'nope', 'b'), 'link: "#nope" finds nothing');
  throws(() => run1({}, 9, 'a', 'nope'), 'link: "#nope" finds nothing');
  throws(() => kit.link(9, '#ab', 'div', '#b', 0, 1), 'elements, it must be one');
  throws(() => run1({}, 9, 'a', 'b', 'ln'), 'link: <line> is not an SVG path');
  throws(() => run1({}, 9, 'a', 'b', 'own'), 'link: the element has its own stroke-dasharray');
  throws(() => run1({ bend: NaN }), 'link: bend is NaN');
  throws(() => run1({ gap: Infinity }), 'link: gap is Infinity');
  throws(() => run1({ sides: ['up', 'left'] }), 'are not two of');
  throws(() => run1({ sides: ['left'] }), 'are not two of');
  throws(() => kit.link(9, '#ab', '#a', '#b', 0, -1), 'link: dur is -1');
});
""")

    def test_along(self):
        world = (box("h", 200, 120, 10, 6) + '<span id="inline">x</span>'
                 + svg(path("p", "M20 20 H120 V100") + path("zero", "M5 5") + '<g transform="translate(7,3)">'
                       '<rect id="r" x="50" y="60" width="10" height="4" transform="translate(99,0)"/></g>'))
        body = (f'<div id="world" style="position:absolute;width:320px;height:180px">{world}</div>' + box("free", 0, 0, 8, 8)
                + '<div style="position:absolute;transform:rotate(90deg) scale(2)">' + box("turned", 4, 4) + "</div>"
                + svg('<g transform="translate(10,0)">' + path("q", "M0 0 H100") + "</g>", 'viewBox="0 0 160 90"', "vb"))
        self.page(body, """
const go = (t, id, line = '#p', opts = { ease: (v) => v }) => kit.along(t, '#' + id, line, 1, 2, opts);
const hidden = (id) => el(id).style.visibility === 'hidden';
check('visible only on the way', () => {
  for (const [t, is] of [[0, true], [1, false], [2.9, false], [3, true], [9, true]]) { go(t, 'h'); eq(hidden('h'), is, `t ${t}`); }
  kit.along(1, '#h', '#p', 1, 0); eq(hidden('h'), true, 'dur 0');
});
check('centred on the path, HTML and SVG', () => {
  for (const id of ['h', 'r', 'free', 'turned']) {
    go(1, id); near(mid(id), [20, 20], id + ' start');
    go(2, id); near(mid(id), [110, 20], id + ' half');
    go(2.5, id); near(mid(id), [120, 55], id + ' corner passed');
  }
});
check('in a camera layer, and from outside it', () => {
  kit.camera(9, '#world', [[0, 1, 10, 10, 160]]);
  for (const id of ['h', 'r', 'free']) { go(2, id); near(mid(id), [200, 20], id); }
  el('world').style.transform = '';
});
check('viewBox and group transform of the path', () => { go(2, 'h', '#q'); near(mid('h'), [120, 0]); });
check('turn', () => {
  const angle = (id) => Number(/rotate[(](.*)deg/.exec(el(id).style.transform)[1]);
  go(1.5, 'h', '#p', { turn: true, ease: (v) => v }); near([angle('h')], [0]);
  go(2.5, 'h', '#p', { turn: true, ease: (v) => v }); near([angle('h')], [90]); near(mid('h'), [120, 55], 'turned stays centred');
  go(2.5, 'r', '#p', { turn: true, ease: (v) => v }); near([angle('r')], [90]); near(mid('r'), [120, 55]);
  go(2.5, 'turned', '#p', { turn: true, ease: (v) => v }); near([angle('turned')], [0], 'inside a rotated parent');
  go(2, 'h', '#zero', { turn: true }); near(mid('h'), [5, 5], 'zero-length path');
});
check('out of order', () => unordered((t) => { go(t, 'h'); go(t, 'r', '#p', { turn: true }); }, [0, 1, 1.7, 2.5, 3, 4]));
check('errors', () => {
  throws(() => go(2, 'nope'), 'along: "#nope" finds nothing');
  throws(() => go(2, 'h', '#nope'), 'along: "#nope" finds nothing');
  throws(() => go(2, 'h', '#h'), 'along: <div> is not an SVG');
  throws(() => go(2, 'inline'), 'along: <span> is inline');
  throws(() => kit.along(NaN, '#h', '#p', 0, 1), 'along: t is NaN');
  throws(() => kit.along(1, '#h', '#p', 0, -2), 'along: dur is -2');
});
""")

    def test_plot_lines(self):
        body = svg(path("p") + path("m") + path("q") + path("n", extra='style="stroke-linecap:square"') + '<rect id="r"/>')
        self.page(body, """
const g = kit.plot({ box: [10, 20, 100, 100], x: [0, 4], y: [0, 10] });
const pts = [[0, 0], [1, 10], [2, null], [3, 5], [4, 5]];
const line = (t, points = pts) => g.line(t, '#p', points, 1, 4);
check('X and Y', () => {
  eq([g.X(0), g.X(4), g.Y(0), g.Y(10), g.Y(5)], [10, 110, 120, 20, 70]);
  throws(() => g.X(4.1), 'plot.X: x = 4.1 is outside [0, 4]');
  throws(() => g.Y(-1), 'plot.Y: y = -1 is outside');
  throws(() => g.X(NaN), 'plot.X: x is NaN');
});
check('line by x at a constant rate, last point interpolated', () => {
  line(0); eq(d('p'), '', 'before from'); line(1); eq(d('p'), '', 'at from');
  line(1.5); eq(d('p'), 'M 10 120 L 22.5 70');
  line(2); eq(d('p'), 'M 10 120 L 35 20');
  line(3.5); eq(d('p'), 'M 10 120 L 35 20', 'never past a gap');
  line(4.5); eq(d('p'), 'M 10 120 L 35 20 M 85 70 L 97.5 70');
  line(99); eq(d('p'), 'M 10 120 L 35 20 M 85 70 L 110 70');
  g.line(1, '#p', pts, 1, 0); eq(d('p'), 'M 10 120 L 35 20 M 85 70 L 110 70', 'dur 0');
});
check('gaps: null entries, ends and a lone point', () => {
  line(9, [null, [1, 0], [2, 0], null]); eq(d('p'), 'M 35 120 L 60 120', 'null at the ends');
  line(1.5, [null, [1, 0], [2, 0]]); eq(d('p'), '', 'the clock is the x range, not the data');
  el('p').style.strokeLinecap = '';
  line(9, [[0, 0], [1, 0], null, [2, 5], null, [3, 0], [4, 0]]);
  eq(d('p'), 'M 10 120 L 35 120 M 60 70 h 0 M 85 120 L 110 120');
  eq(el('p').style.strokeLinecap, 'round', 'a lone point is painted');
  line(9, [[4, 5]]); eq(d('p'), 'M 110 70 h 0', 'a single point');
});
check('line out of order', () => unordered((t) => line(t), [0, 1.5, 2, 3.5, 4.5, 5, 6]));
const lone = [[0, 0], [1, 0], null, [2, 5], null, [3, 0], [4, 0]];
check('a lone point paints the same in any order: the cap comes from all the data', () => {
  unordered((t) => g.line(t, '#q', lone, 1, 4), [0, 1.5, 2, 3.5, 4.5, 5, 6]);
});
check('morph with a lone point out of order, and the cap put back', () => {
  unordered((t) => g.morph(t, '#n', lone, lone, 1, 2), [0, 1, 2, 3, 4]);
  eq(el('n').style.strokeLinecap, 'round');
  g.line(9, '#n', pts.slice(0, 2), 0, 1); eq(el('n').style.strokeLinecap, 'square', 'the own one comes back');
  g.line(9, '#q', pts.slice(0, 2), 0, 1); eq(el('q').style.strokeLinecap, '', 'none of its own');
});
check('the end of the clock is the end of x', () => {
  const h = kit.plot({ box: [10, 20, 100, 100], x: [0.2, 0.9], y: [0, 1] });
  h.line(9, '#p', [[0.2, 0], [0.5, null], [0.9, 1]], 0, 1); near(nums('p').slice(-3), [110, 20, 0], 'lone point at x max');
});
check('morph', () => {
  const to = [[0, 10], [1, 0], [2, null], [3, 5], [4, 7]];
  const morph = (t, dur = 2) => g.morph(t, '#m', pts, to, 1, dur, { ease: (v) => v });
  morph(0); eq(d('m'), 'M 10 120 L 35 20 M 85 70 L 110 70', 'before');
  morph(2); eq(d('m'), 'M 10 70 L 35 70 M 85 70 L 110 60');
  morph(9); eq(d('m'), 'M 10 20 L 35 120 M 85 70 L 110 50');
  morph(1, 0); eq(d('m'), 'M 10 20 L 35 120 M 85 70 L 110 50', 'dur 0');
  unordered(morph, [0, 1, 1.5, 2, 3, 4]);
  g.morph(9, '#m', pts, to, 0, 1, { ease: () => 3 }); eq(d('m'), 'M 10 20 L 35 120 M 85 70 L 110 50', 'no overshoot');
  throws(() => g.morph(0, '#m', pts, to.slice(1), 0, 1), 'plot.morph: before has 5 points and after has 4');
  throws(() => g.morph(0, '#m', [[0, 1], [1, 1]], [[0, 1], [2, 1]], 0, 1), 'plot.morph: x differs at point 1');
  throws(() => g.morph(0, '#m', [[0, 1], [1, 1]], [[0, 1], null], 0, 1), 'plot.morph: the gaps differ at point 1');
  throws(() => g.morph(0, '#m', [[0, 1]], [[0, 11]], 0, 1), 'plot.morph: y = 11 is outside');
  throws(() => g.morph(0, '#nope', pts, to, 0, 1), 'plot.morph: "#nope" finds nothing');
  throws(() => g.morph(0, '#r', pts, to, 0, 1), 'plot.morph: <rect> is not an SVG path');
});
check('line errors, also before from', () => {
  const no = (points, needle) => throws(() => g.line(0, '#p', points, 1, 4), needle);
  no([[0, 11]], 'plot.line: y = 11 is outside [0, 10]: nothing leaves the frame');
  no([[-1, 1]], 'plot.line: x = -1 is outside');
  no([[0, NaN]], 'plot.line: y is NaN');
  no([[0, Infinity]], 'plot.line: y is Infinity');
  no([[NaN, 1]], 'plot.line: x is NaN');
  no([[0, undefined]], 'plot.line: y is undefined');
  no([[1, 1], [1, 2]], 'plot.line: x does not increase');
  no([[2, 1], null, [1, 2]], 'x does not increase');
  no([[2, null], [1, 2]], 'x does not increase');
  no([], 'plot.line: there is no measured point');
  no([null, [1, null]], 'there is no measured point');
  no([[1, 2, 3]], 'is not [x, y]');
  no(7, 'points must be a list');
  throws(() => g.line(0, '#nope', pts, 1, 4), 'plot.line: "#nope" finds nothing');
  throws(() => g.line(0, '#r', pts, 1, 4), 'is not an SVG path');
  throws(() => g.line(0, '#p', pts, 1, -4), 'plot.line: dur is -4');
});
check('frame errors', () => {
  const ok = { box: [0, 0, 10, 10], x: [0, 1], y: [0, 1] };
  const no = (over, needle) => throws(() => kit.plot({ ...ok, ...over }), needle);
  no({ x: [1, 0] }, 'plot: x range [1,0] is reversed or empty');
  no({ y: [2, 2] }, 'plot: y range [2,2] is reversed or empty');
  no({ x: [0, Infinity] }, 'plot: x is Infinity');
  no({ y: [NaN, 1] }, 'plot: y is NaN');
  no({ x: undefined }, 'plot: x must be [min, max]');
  no({ box: [0, 0, 10] }, 'plot: box must be');
  no({ box: [0, 0, 0, 10] }, 'it is empty');
  no({ box: [0, NaN, 10, 10] }, 'plot: box is NaN');
});
""")

    def test_plot_bars(self):
        rects = "".join(f'<rect class="b" x="{i * 30}" width="20"/>' for i in range(3))
        self.page(svg(rects + path("p")), """
const all = () => [...document.querySelectorAll('.b')].map((r) => [Number(r.getAttribute('y')), Number(r.getAttribute('height'))]);
const g = kit.plot({ box: [0, 0, 100, 100], x: [0, 3], y: [-5, 5] });
const bars = (t, opts = { ease: (v) => v }) => g.bars(t, '.b', [5, -5, 0], 1, 2, opts);
check('grow from zero, up and down', () => {
  bars(0); eq(all(), [[50, 0], [50, 0], [50, 0]], 'before');
  bars(2); eq(all(), [[25, 25], [50, 25], [50, 0]]);
  bars(9); eq(all(), [[0, 50], [50, 50], [50, 0]]);
  g.bars(1, '.b', [5, -5, 0], 1, 0); eq(all(), [[0, 50], [50, 50], [50, 0]], 'dur 0');
});
check('step', () => { bars(2, { step: 1, ease: (v) => v }); eq(all(), [[25, 25], [50, 0], [50, 0]]); });
check('out of order', () => unordered((t) => bars(t, { step: 0.4 }), [0, 1, 1.5, 2, 3, 4]));
check('cut axis', () => {
  const high = { box: [0, 0, 100, 100], x: [0, 3], y: [10, 20] };
  throws(() => kit.plot(high).bars(0, '.b', [15, 15, 15], 0, 1), 'plot.bars: zero is not in y [10,20]');
  throws(() => kit.plot({ ...high, y: [-20, -10] }).bars(0, '.b', [-15, -15, -15], 0, 1), 'zero is not in y');
  kit.plot({ ...high, cut: true }).bars(9, '.b', [15, 20, 10], 0, 1); eq(all(), [[50, 50], [0, 100], [100, 0]]);
  kit.plot({ ...high, y: [-20, -10], cut: true }).bars(9, '.b', [-15, -20, -10], 0, 1); eq(all(), [[0, 50], [0, 100], [0, 0]]);
});
check('errors', () => {
  const no = (values, needle, sel = '.b') => throws(() => g.bars(0, sel, values, 1, 2), needle);
  no([1, 2], 'plot.bars: 3 rect for 2 values');
  no([1, 2, 3, 4], 'plot.bars: 3 rect for 4 values');
  no([1, 6, 1], 'plot.bars: value = 6 is outside [-5, 5]');
  no([1, NaN, 1], 'plot.bars: value is NaN');
  no([1, null, 1], 'plot.bars: value is null');
  no(5, 'values must be a list');
  no([1], 'plot.bars: ".nope" finds nothing', '.nope');
  no([1], 'plot.bars: <path> is not an SVG rect', '#p');
  throws(() => g.bars(0, '.b', [1, 1, 1], 0, 1, { step: NaN }), 'plot.bars: step is NaN');
});
""")

    def test_an_error_of_a_scene_fails_the_check(self):
        self.write(seek="kit.draw(t,'#nope',0,1)")
        self.fails('draw: "#nope" finds nothing', "check")


if __name__ == "__main__":
    unittest.main()
