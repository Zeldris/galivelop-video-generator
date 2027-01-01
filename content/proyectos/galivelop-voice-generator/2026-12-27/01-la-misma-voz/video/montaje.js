// El montaje. El agua, el cuerpo de la onda, sus salpicaduras y su reflejo vienen de la prueba aprobada (pruebas/onda-aprobada.html),
// sin sus aros en el agua. Los tiempos salen de cuts.js y las formas de datos.js: los dos los escribe datos.py al medir los audios.
const MAR = 'img/mar-provisional.webp';   // el definitivo: img/mar.webp (P-vshj44)
const BOYA = null;                        // cuando llegue (P-vshj44): sale a la izquierda en la 1 y abajo a la derecha en la 6

const D = window.DATOS, K = globalThis.CUTS;
const C = { acc: '#d9467a', dark: '#8f2148', deep: '#b8335f', ink: '#0d171e', line: '#1d2226', cream: '#f3efe2' };
const VIVA = { skin: C.acc, side: C.dark, top: C.deep, shade: C.deep, hatch: C.dark, edge: C.line, glass: '#4a1a38' };
const APAGADA = { skin: '#34505f', side: '#1a2c36', top: '#25404e', shade: '#284250', hatch: '#1a2c36', edge: '#0f1b22', glass: '#14262f' };
const HUESO = { skin: C.cream, side: '#a79f88', top: '#c9c2ac', shade: '#dcd6c3', hatch: '#a79f88', edge: C.line, glass: '#5d6a6e' };
const W = 1920, H = 1080, BASE = 690, TALL = 350;
const $ = (id) => document.getElementById(id), g = $('c').getContext('2d'), top2 = $('top').getContext('2d'), wp = $('wipe').getContext('2d');
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k;
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const pop = (s) => s <= 0 ? 0 : 1 - Math.exp(-11 * s) * Math.cos(19 * s);
const noise = (n) => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
const keys = (t, list) => { for (let i = 1; i < list.length; i++) if (t < list[i][0]) { const [a, b] = [list[i - 1], list[i]], k = ease((t - a[0]) / (b[0] - a[0])); return a.slice(1).map((v, n) => mix(v, b[n + 1], k)); } return list.at(-1).slice(1); };
const show = (id, on) => { $(id).style.display = on ? '' : 'none'; };
const sea = new Image(); sea.src = MAR;

function facets(p, eps) {
  if (p.length < 3) return p;
  const a = p[0], b = p.at(-1); let far = 0, at = 0;
  p.forEach((q, i) => { const d = Math.abs(q.v - (a.v + (b.v - a.v) * (q.t - a.t) / Math.max(1e-6, b.t - a.t))); if (i && i < p.length - 1 && d > far) { far = d; at = i; } });
  return far > eps ? [...facets(p.slice(0, at + 1), eps).slice(0, -1), ...facets(p.slice(at), eps)] : [a, b];
}
const path = (q, p) => { q.beginPath(); p.forEach(([x, y], i) => i ? q.lineTo(x, y) : q.moveTo(x, y)); q.closePath(); };
function paint(q, p, fill, stroke, width) { path(q, p); q.fillStyle = fill; q.fill(); if (width) { q.strokeStyle = stroke; q.lineWidth = width; q.stroke(); } }

// --- el agua: la de la prueba ------------------------------------------------
function water(t, x0, s) {
  const z = 1.12 * (1 + (s - 1) * .5), w = W * z, k = sea.height / H;
  for (let y = 0; y < H; y += 3) {
    const far = y / H, sway = (2 + 7 * far) * Math.sin(y * .021 / (.35 + far) + t * 1.5) + 3 * far * Math.sin(y * .09 - t * 2.3);
    const src = clamp(BASE + (y - BASE) / z + (1 + 3.5 * far) * Math.sin(y * .03 / (.4 + far) - t * 1.9), 0, H - 4);
    let x = (-x0 * s * (.86 + .14 * y / BASE) + sway - 60) % (2 * w); if (x > 0) x -= 2 * w;
    for (let n = 0; x < W; x += w, n++) {
      if (x + w <= 0) continue;
      g.save(); if (n % 2) { g.translate(x + w, 0); g.scale(-1, 1); } else g.translate(x, 0);
      g.drawImage(sea, 0, src * k, sea.width, 3 * k, 0, y, w + 1, 3.5); g.restore();
    }
  }
}

// --- el cuerpo: línea de agua en y = 0 ----------------------------------------
// L: el lomo, de punta a punta. face: el corte, en color hueso. bold: lo que engorda el trazo en las pequeñas.
function body(q, L, face, pal, bold = 1) {
  const ex = 27, ey = -17, tip = L.at(-1)[0];
  q.save(); q.beginPath(); q.rect(-4000, -3000, 9000, 3002); q.clip(); q.lineJoin = 'bevel';
  for (let i = 0; i < L.length - 1; i++) {
    const [a, b] = [L[i], L[i + 1]];
    paint(q, [a, b, [b[0] + ex, b[1] + ey], [a[0] + ex, a[1] + ey]], b[1] > a[1] ? pal.side : pal.top, pal.edge, 3 * bold);
  }
  if (face) paint(q, [[face[0], 9], face, [face[0] + 62, face[1] - 39], [face[0] + 62, 9]], C.cream, pal.edge, 5 * bold);
  q.lineJoin = 'miter'; q.miterLimit = 3;
  const skin = [...L, [tip, 40], [L[0][0], 40]];
  paint(q, skin, pal.skin); path(q, skin); q.save(); q.clip();
  for (let i = 1; i < L.length - 1; i++) {
    const [o, p, n] = [L[i - 1], L[i], L[i + 1]], h = -p[1];
    if (h < 26) continue;
    if (p[1] <= o[1] && p[1] < n[1]) paint(q, [p, n, [mix(p[0], n[0], .62), 9], [mix(p[0], n[0], .12) - h * .05, mix(p[1], 0, .62)]], pal.shade);
    if (bold > 1) continue;
    q.strokeStyle = pal.hatch; q.lineWidth = 3 * bold; q.beginPath();
    for (let m = 0; m < 3; m++) { const x = p[0] - 9 + m * 11, y = p[1] + h * (.2 + .1 * m); q.moveTo(x, y); q.lineTo(x - h * .05, y + h * (.36 - .08 * m)); }
    q.stroke();
  }
  q.restore(); path(q, skin); q.strokeStyle = pal.edge; q.lineWidth = 6 * bold; q.stroke(); q.restore();
}
function foam(q, x0, x1, t, width) {
  q.strokeStyle = C.cream; q.lineWidth = width; q.lineJoin = 'round'; q.beginPath();
  for (let x = x0; x <= x1; x += 13) q.lineTo(x, 3 + 3.2 * Math.sin(x * .05 + t * 4) + 2 * Math.sin(x * .13 - t * 6));
  q.stroke();
}
const spare = document.createElement('canvas'); spare.width = W; spare.height = 420; const r = spare.getContext('2d');
function reflection(L, color, ox, oy, z, t) { // roto en tiras, más cuanto más lejos del cuerpo
  r.clearRect(0, 0, W, 420);
  paint(r, [...L, [L.at(-1)[0], 0], [L[0][0], 0]].map(([x, y]) => [ox + z * (x - y * .1), -y * .62 * z]), color);
  for (let y = 0; y < 300; y += 3) {
    g.globalAlpha = .62 * (1 - y / 320) * (Math.sin(y * .32 - t * 5) > .72 - y / 900 ? .35 : 1);
    g.drawImage(spare, 0, y, W, 3, (2 + y * .07) * Math.sin(y * .13 + t * 4.2), oy + y, W, 3);
  }
  g.globalAlpha = 1;
}
function mark(q, x, y, s, k) {
  if (k <= 0) return; q.save(); q.translate(x, y); q.scale(k, k); q.fillStyle = C.ink; q.strokeStyle = C.cream; q.lineWidth = s * .16; q.fillRect(-s, -s, 2 * s, 2 * s); q.strokeRect(-s, -s, 2 * s, 2 * s);
  q.strokeStyle = C.cream; q.lineWidth = s * .34; q.beginPath(); q.moveTo(-s * .5, -s * .5); q.lineTo(s * .5, s * .5); q.moveTo(s * .5, -s * .5); q.lineTo(-s * .5, s * .5); q.stroke(); q.restore();
}

// --- la onda que habla: una línea de la narración, entera ----------------------
const TAIL = [[26, .11], [58, .13], [92, .05], [128, .03]];
function voice(n, pps, from = 0, eps = .07) {
  const l = D.lines[n], a = Math.max(from, l.from) - .03, end = l.to;
  const level = (t) => { const x = t * l.rate, i = Math.floor(x); return t < a || t > end + .1 ? 0 : mix(l.level[i] ?? 0, l.level[i + 1] ?? 0, x - i); };
  const raw = []; for (let t = a; t < end; t += 1 / l.rate) raw.push({ t, v: level(t) });
  const v = facets(raw, eps).map((p) => ({ ...p, x: (p.t - a) * pps }));
  const last = (end - a) * pps;
  TAIL.forEach(([x, lv], i) => v.push({ t: end + .02 + i * .07, x: last + x, v: lv }));
  return { at: l.at, a, end, pps, level, v, last, beats: v.filter((p, i) => i && i < v.length - 1 && p.v > .5 && p.v >= v[i - 1].v && p.v >= v[i + 1].v) };
}
function spine(k, s, t) { // el lomo en el segundo s de su audio, con la sílaba que suena corriendo por él
  const head = clamp(s - k.a, 0, k.end - k.a) * k.pps, over = s - k.end, still = k.cut && over >= 0, rest = over > 0 && !k.cut ? ease(over / 1.15) : 0, pts = [];
  const put = (x, v, born) => {
    const d = Math.max(0, head - x) / 40, age = s - born, wave = still ? 0 : k.level(s - .02 - d / 26) * Math.exp(-d / 13);
    const grown = 1 - (1 - (k.wait ?? .5)) * Math.exp(-9 * age) * Math.cos(17 * age);
    const up = v * (k.tall ?? TALL) * grown * (.8 + .26 * wave + (still ? 0 : .035 * Math.sin(t * 2.6 - x * .0055))) * (1 - rest * (.34 + .5 * Math.exp(-d / 5)));
    pts.push([x + up * .13 * wave, -up]);
  };
  for (const p of k.v) if (p.t <= s) put(p.x, p.v, p.t);
  if (!pts.length && !k.wait) return null;
  const talking = s < k.end && s >= k.a;
  if (talking) put(head, k.level(s), s - .12);
  if (k.wait) for (const p of k.v) if (p.t > s && p.x > head + 8) pts.push([p.x, -p.v * k.tall * k.wait]); // lo que aún no ha dicho, bajo y a la espera
  const sink = still ? 8 : 5 + 4 * Math.sin(t * 1.9) + 16 * ease(over / 1.1);
  return [[pts[0][0] - 26, 0], ...pts, ...(still ? [] : [[pts.at(-1)[0] + (talking && !k.wait ? 26 + 34 * k.level(s) : 26), 0]])].map(([x, y]) => [x, y + sink]);
}
function drops(k, s) {
  for (const [n, p] of k.beats.entries()) for (let i = 0; i < 5; i++) {
    const age = s - p.t + .03; if (age < 0 || age > .62) continue;
    const a = noise(n * 9 + i), b = noise(n * 9 + i + 40), x = p.x + 34 + (a * 150 + 20) * age * 1.6, y = -(200 + 240 * b) * p.v * age + 760 * age * age, z = 7 + 9 * a;
    if (y < 0) paint(g, [[x, y - z], [x + z * .7, y], [x, y + z], [x - z * .7, y]], C.cream, C.line, 1.5);
  }
}

// --- escena 1 ------------------------------------------------------------------
const UNO = { ...voice(0, 280), tall: 285, wait: .2 };
function uno(t) {
  const [ox, z] = keys(t, [[0, 400, 1], [2.4, 385, .98], [5.9, 340, .91]]), oy = 868; // a la izquierda queda el sitio de la boya
  water(t, (430 - ox) / z + 200, z);
  const L = spine(UNO, t - UNO.at, t);
  if (!L) return;
  reflection(L, VIVA.glass, ox, oy, z, t);
  g.setTransform(z, 0, 0, z, ox, oy); drops(UNO, t - UNO.at); body(g, L, null, VIVA); foam(g, L[0][0] - 14, L.at(-1)[0] + 14, t, 5);
  g.setTransform(1, 0, 0, 1, 0, 0);
}

// --- las lecturas ----------------------------------------------------------------
const LONG = 440, SIZE = .42, SMALL = 1.3; // ancho de la más larga de cada frase, escala de la fila de cerca y grosor del trazo
const ROWS = [{ name: 'narra', y: 470, s: .88 }, { name: 'dato', y: 680, s: .94 }, { name: 'guia', y: 885, s: 1 }];
function shapes(when) {
  return ROWS.flatMap((row, line) => D.readings[when][row.name].map((d, i) => {
    const SEC = LONG / Math.max(...['antes', 'ahora'].flatMap((w) => D.readings[w][row.name].map((o) => o.dur)));
    const cut = d.why.corte !== undefined, end = cut ? d.why.corte : d.dur, raw = [];
    const level = (t) => { const x = t * D.rate, n = Math.floor(x); return mix(d.level[n] ?? 0, d.level[n + 1] ?? 0, x - n); };
    for (let t = 0; t < end - .06; t += 1 / D.rate) raw.push({ t, v: level(t) });
    if (cut) raw.push({ t: end, v: level(end - .06) });
    while (!cut && raw.at(-1).v < .06) raw.pop();
    while (raw[0].v < .06) raw.shift();
    const v = facets(raw, .24).map((p) => ({ x: p.t * SEC, v: p.v }));
    if (!cut) { const x = v.at(-1).x; TAIL.forEach(([dx, lv]) => v.push({ x: x + dx * .5, v: lv })); }
    return { ...d, sec: SEC, when, line, i, cut, v, bad: Object.keys(d.why).length > 0, wide: v.at(-1).x };
  }));
}
const ANTES = shapes('antes'), AHORA = shapes('ahora');
const HOME = (d) => ({ x: 960 + (d.i - 3.5) * 228 * (.6 + .4 * ROWS[d.line].s), y: ROWS[d.line].y, m: SIZE * ROWS[d.line].s });
// up: cuánto sale del agua. off: segundos desde que se apaga (negativo: aún no). lit: 0 oscura, 1 encendida.
function reading(d, t, { x, y, m }, up, off, lit, ripple = 0) {
  if (up <= .01) return;
  const SEC = d.sec;
  const gone = off >= 0, pal = lit > .5 && !gone ? VIVA : APAGADA, seed = d.i * 1.7 + d.line * 2.3;
  const jolt = gone ? Math.exp(-6 * off) * Math.sin(21 * off) : 0, hop = lit > 0 && lit < 1 ? Math.sin(Math.PI * lit) * .22 : 0;
  const bob = 7 * Math.sin(t * 1.9 + seed) + (gone ? 14 * (1 - Math.exp(-5 * off)) : 0) + (1 - up) * 470;
  const line = d.v.map((p) => [p.x - d.wide / 2 - jolt * 26 * p.x / d.wide, -p.v * TALL * 1.05 * (1 + hop + .03 * Math.sin(t * 2.6 - p.x * .02 + seed) + ripple * Math.exp(-((p.x / d.wide * 1.4 - .2 - d.scan) ** 2) * 40)) + bob]);
  const L = d.cut ? [[line[0][0] - 20, bob], ...line] : [[line[0][0] - 20, bob], ...line, [line.at(-1)[0] + 20, bob]];
  const end = L.at(-1)[0];
  g.save(); g.setTransform(m, 0, 0, m, x, y);
  g.globalAlpha = .5; paint(g, [...L, [end, 0], [L[0][0], 0]].map(([a, y], i) => [a, Math.min(0, y), i]).map(([a, b, i]) => [a - b * .16 + 5 * Math.sin(i * 2.1 + t * 4), -b * .42 + 8]), pal.glass); g.globalAlpha = 1;
  g.beginPath(); g.rect(-900, -1500, 1800, 1504); g.clip();
  const shown = gone ? pop(off) : 0, at = (s) => { const X = s * SEC - d.wide / 2; for (let i = 1; i < line.length; i++) if (X < line[i][0]) return mix(line[i - 1][1], line[i][1], clamp((X - line[i - 1][0]) / (line[i][0] - line[i - 1][0]))); return bob; };
  if (d.why.clic !== undefined && shown) { // una aguja, en su segundo
    const X = d.why.clic * SEC - d.wide / 2, h = mix(bob, at(d.why.clic) - 190, shown);
    paint(g, [[X - 24, bob], [X, h], [X + 24, bob]], C.cream, C.line, 4);
  }
  body(g, L, d.cut && L.at(-1)[1] < 0 ? L.at(-1) : null, pal, SMALL);
  if (d.why.clic !== undefined && shown) { const X = d.why.clic * SEC - d.wide / 2; paint(g, [[X - 9, at(d.why.clic) - 60], [X + 9, at(d.why.clic) - 60], [X + 14, Math.max(0, bob)], [X - 14, Math.max(0, bob)]], C.cream, C.line, 5); }
  if (d.why.calidad && shown) { // nota baja: el tramo peor, áspero
    g.beginPath();
    for (let s = Math.max(.3, d.why.calidad[0]), n = 0; s < Math.min(d.why.calidad[1], d.wide / SEC); s += .62, n++) { const X = s * SEC - d.wide / 2, Y = at(s), h = (30 + 90 * noise(n * 3 + Math.floor(t * 10) + d.seed)) * shown; g.moveTo(X, Y + 50); g.lineTo(X, Y - h); }
    chalk(11);
  }
  if (d.why.tono && shown) { // el tono medido, sobre la onda: se va de un lado a otro
    g.beginPath(); let pen = false, far = 0; const limit = d.why.tono.length * clamp(off / .35);
    d.why.tono.forEach((v, n) => { if (v === null || n > limit) { if (++far > 4) pen = false; return; } far = 0; const X = n / 20 * SEC - d.wide / 2, Y = bob - 190 - v * 13; pen ? g.lineTo(X, Y) : g.moveTo(X, Y); pen = true; });
    chalk(14);
  }
  g.restore(); g.setTransform(m, 0, 0, m, x, y);
  const half = (d.wide / 2 + 12) * clamp(up * 2.5); foam(g, -half, half + (d.cut ? 50 : 0), t + seed, 8);
  mark(g, 0, 66, 46, gone ? pop(off - .08) * clamp(up * 1.6 - .6) : 0); // bajo el agua: no tapa la onda
  g.setTransform(1, 0, 0, 1, 0, 0);
}
const chalk = (w) => { g.lineJoin = 'round'; g.strokeStyle = C.line; g.lineWidth = w + 13; g.stroke(); g.strokeStyle = C.cream; g.lineWidth = w; g.stroke(); };
for (const d of [...ANTES, ...AHORA]) d.scan = -1;
// La cámara: qué punto se mira y de cerca; lo lejano se mueve menos.
const place = (h, cam, p) => { const k = 1 + (cam[2] - 1) * p; return { x: W / 2 + (h.x - W / 2) * k - (cam[0] - W / 2) * k, y: 560 + (h.y - 560) * k - (cam[1] - 560) * k, m: h.m * k }; };
const NEAR = [.8, .92, 1.06];
const drift = (t) => 9 * Math.sin(t * .7);

// --- escenas 3 y 4 -----------------------------------------------------------------
const T3 = K.cinco, V3 = D.lines[2].at, V4 = D.lines[3].at, T4 = K.diecisiete;
// Cuándo se apaga cada una: la fila de cerca, despacio; el resto, en cascada. Acaba al decir «cinco».
{ let t = V3 + 2.55; for (const d of ANTES.filter((d) => d.line === 2 && d.bad)) { d.off = t; t += .24; }
  ANTES.filter((d) => d.line < 2 && d.bad).sort((a, b) => a.i - b.i || b.line - a.line).forEach((d, n) => { d.off = V3 + 4.3 + n * .088; }); }
{ const order = (d) => d.i * .11 + (2 - d.line) * .16;
  for (const d of AHORA) d.on = V4 + 5.35 + order(d); }
const EX = (() => { const e = D.example, raw = e.level.map((v, i) => ({ t: i / D.rate, v })); return facets(raw, .2).map((p) => ({ x: p.t * 30, v: p.v })); })();
function example(t, cam) { // el ejemplo de cómo hablar: su onda, de punta a punta
  const s = t - V4 - 2.25, k = pop(s * .55), sink = 260 * ease((t - V4 - 6.9) / .6); if (s <= 0 || sink >= 260) return; // se hunde antes de que la cámara se acerque
  const wide = EX.at(-1).x, scan = s / 1.7, h = place({ x: mix(2400, 1500, clamp(k, 0, 1.03)), y: 250, m: .9 }, cam, .9);
  const L = EX.map((p) => [p.x - wide / 2, -p.v * 150 * (1 + .35 * Math.exp(-((p.x / wide - scan) ** 2) * 70)) + 5 * Math.sin(t * 1.9) + sink]);
  L.unshift([-wide / 2 - 20, 4 + sink]); L.push([wide / 2 + 24, 4 + sink]);
  g.setTransform(h.m, 0, 0, h.m, h.x, h.y);
  g.globalAlpha = .45; paint(g, L.map(([x, y], i) => [x, Math.min(4, y), i]).map(([x, y, i]) => [x - y * .16 + 4 * Math.sin(i * 2.1 + t * 4), -y * .42 + 6]), HUESO.glass); g.globalAlpha = 1;
  body(g, L, null, HUESO, 1); foam(g, -wide / 2 - 30, wide / 2 + 36, t, 4); g.setTransform(1, 0, 0, 1, 0, 0);
}
function filas(t) {
  const cam = keys(t, [[T3, 960, 575, 1.06], [V3 + 1.3, 960, 560, 1], [V3 + 2.6, 440, 790, 1.7], [V3 + 4.1, 1400, 790, 1.6], [V3 + 5.1, 960, 560, 1], [V4 + 1, 960, 560, 1], [V4 + 2.1, 960, 565, 1.03], [V4 + 4.4, 960, 560, 1], [V4 + 7.5, 960, 560, 1], [V4 + 8.4, 1500, 785, 2.05], [K.entera + 1, 1520, 785, 2.12]]);
  cam[0] += drift(t);
  water(t, (cam[0] - 960) * .6 + 700, 1 + (cam[2] - 1) * .6);
  if (t < V4 + 2.6) for (const d of ANTES) {
    const born = T3 + .15 + d.line * .5 + d.i * .05, sink = ease((t - V4 - .85 - d.i * .07 - d.line * .1) / .45);
    reading(d, t, place(HOME(d), cam, NEAR[d.line]), pop((t - born) * .8) * (1 - sink), d.bad ? t - d.off : -1, 1);
  }
  example(t, cam);
  if (t > V4 + 1.2) for (const d of AHORA) {
    const born = V4 + 1.45 + d.i * .07 + d.line * .1; d.scan = (t - V4 - 4.1 - d.i * .03) / 1.1;
    reading(d, t, place(HOME(d), cam, NEAR[d.line]), pop((t - born) * .8), d.bad ? t - d.on : -1, d.bad ? 0 : clamp((t - d.on) / .22), .22);
  }
}

// --- escena 6 ------------------------------------------------------------------------
const V6 = D.lines[4].at, SIETE = AHORA.filter((d) => d.bad), PLANE = V6 + 2.45;
const FIRMA = voice(4, 290, 3.0); // a 340, la cola pasaba del borde del plano magenta y se metía en el mar
const SUELTAS = [[390, 440, .5], [1010, 400, .48], [1560, 450, .5], [290, 800, .68], [730, 745, .64], [1170, 815, .68], [1620, 760, .64]];
const PARQUE = [[1400, 260, .25], [1600, 200, .25], [1800, 270, .25], [1320, 800, .42], [1380, 530, .42], [1610, 650, .42], [1690, 420, .25]]; // cuatro lejos y tres cerca; abajo a la derecha, el sitio de la boya
function cierre(t) {
  const go = ease((t - PLANE + .1) / .95), z = mix(1.06, 1, ease((t - K.cierre) / 3));
  water(t, 300 + 260 * go + 14 * (t - K.cierre), z);
  SIETE.forEach((d, n) => {
    const dip = (t - V6 - 1.62 - n * .07) / .62, up = dip > 0 && dip < 1 ? 1 - Math.sin(Math.PI * dip) : 1; // «a repetir»: bajan y vuelven a salir, igual de apagadas
    const [x, y, m] = SUELTAS[n].map((v, i) => mix(v, PARQUE[n][i], go));
    reading(d, t, { x: 960 + (x - 960) * z + drift(t + n), y: 560 + (y - 560) * z, m: m * z }, up, t - K.cierre + .6, 0);
  });
  const p = ease((t - PLANE) / .6), edge = mix(-260, 1290, p);
  if (p > 0) paint(top2, [[0, 0], [edge, 0], [edge - 190, H], [0, H]], '#ce3c71');
  const b = (t - PLANE - .35), lift = 60 * Math.exp(-9 * Math.max(0, b));
  show('logo', b > 0); show('name', b > .1); $('logo').style.transform = `translateX(${-lift * 6}px)`; wipeIn('name', ease((b - .1) / .35), 0);
  const s = t - V6, L = b > 0 && spine(FIRMA, s, t);
  if (L) { const m = .98, oy = 838; top2.setTransform(m, 0, 0, m * .5, 122, oy); paint(top2, [...L, [L.at(-1)[0], 14], [L[0][0], 14]], '#fff');
    top2.setTransform(1, 0, 0, 1, 0, 0); }
}

// --- las escenas 2 y 5: las dos grabaciones ------------------------------------------
// Mismo encuadre y misma escala en las dos: lo único que cambia es cómo acaba. La onda es la de su audio, medida en datos.py.
const PPS = 560, X0 = 225, AGUA = 650, ALTA = 370; // px por segundo de grabación, dónde empieza, línea de agua y altura de la voz a pleno nivel
function grabacion(name, cut) {
  const l = D.takes[name], a = l.from - .03, end = l.end;
  const level = (t) => { const x = t * l.rate, i = Math.floor(x); return t < a || t > end ? 0 : mix(l.level[i] ?? 0, l.level[i + 1] ?? 0, x - i); };
  const raw = []; for (let t = a; t < end - (cut ? .1 : 0); t += 1 / l.rate) raw.push({ t, v: level(t) });
  if (cut) raw.push({ t: end, v: Math.max(...Array.from({ length: 13 }, (_, i) => level(end - i / l.rate))) }); // a pico: lo más alto de su última décima
  else while (raw.at(-1).v < .12) raw.pop(); // la entera baja seguida hasta el agua
  const v = facets(raw, .07).map((p) => ({ ...p, x: (p.t - a) * PPS }));
  const last = (end - a) * PPS;
  if (!cut) [[34, .11], [80, .075], [135, .04]].forEach(([x, lv], i) => v.push({ t: raw.at(-1).t + .02 + i * .07, x: v.at(-1).x + (i ? x - [34, 80][i - 1] : x), v: lv }));
  return { cut, a, end, level, v, last, pps: PPS, tall: ALTA, wait: 0, beats: v.filter((p, i) => i && i < v.length - 1 && p.v > .5 && p.v >= v[i - 1].v && p.v >= v[i + 1].v) };
}
const ANTES_G = grabacion('antes', true), AHORA_G = grabacion('ahora', false);
const RAYA = X0 + ANTES_G.last; // donde se cortaba: la raya que la de ahora deja atrás
// El segundo de cada palabra, leído en el espectrograma (unos ±0,1 s).
const DICE = {
  antes: [['Funciona', .12], ['en', .66], ['Linux', .76], ['y', 1.14], ['no', 1.28], ['necesita', 1.45], ['conexió—', 1.90]],
  ahora: [['Funciona', .13], ['en', .62], ['Linux', .72], ['y', 1.07], ['no', 1.20], ['necesita', 1.36], ['conexión.', 1.82]],
};
for (const [name, words] of Object.entries(DICE)) {
  const p = $(name);
  words.forEach(([text], i) => { const e = document.createElement('i'); e.textContent = text; e.dataset.read = ''; p.append(e, i < words.length - 1 ? ' ' : ''); });
}
function check(q, x, y, s, k) {
  if (k <= 0) return; q.save(); q.translate(x, y); q.scale(k, k); q.fillStyle = C.ink; q.strokeStyle = C.cream; q.lineWidth = s * .16; q.fillRect(-s, -s, 2 * s, 2 * s); q.strokeRect(-s, -s, 2 * s, 2 * s);
  q.strokeStyle = '#7fd6a8'; q.lineWidth = s * .34; q.beginPath(); q.moveTo(-s * .55, 0); q.lineTo(-s * .12, s * .45); q.lineTo(s * .58, -s * .45); q.stroke(); q.restore();
}
function raya(alpha, grow, push) {
  if (grow <= 0) return; g.save(); g.globalAlpha = alpha; g.setLineDash([22, 18]);
  for (const [w, c] of [[14, C.line], [7, C.cream]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(RAYA, AGUA + 70); g.quadraticCurveTo(RAYA + push, AGUA - 150, RAYA, AGUA + 70 - 420 * grow); g.stroke(); }
  g.restore();
}
function toma(t, cut) {
  const k = cut ? ANTES_G : AHORA_G, at = cut ? K.graba1 : K.graba2, s = t - at, over = s - k.end;
  // el mar no se para; la cámara, quieta: en las dos el mismo sitio
  water(t, 250 + 9 * t, 1);
  if (cut && over > 0) raya(.9, ease((over - .35) / .4), 0);
  if (!cut) raya(.9, ease((t - at + .1) / .4), (() => { const hit = s - (k.end - .05); return hit > 0 ? 40 * Math.exp(-4.5 * hit) * Math.sin(15 * hit) : 0; })());
  const L = spine(k, s, t);
  if (L) {
    const face = cut && over >= 0 ? L.at(-1) : null;
    // al cortarse, un respingo hacia atrás y se queda quieta
    const jolt = face ? -26 * Math.exp(-7 * over) * Math.sin(24 * over) : 0;
    reflection(L, VIVA.glass, X0 + jolt, AGUA, 1, cut && over > 0 ? k.end + at : t);
    g.setTransform(1, 0, 0, 1, X0 + jolt, AGUA); drops(k, s); body(g, L, face, VIVA);
    foam(g, L[0][0] - 14, L.at(-1)[0] + (face ? 62 : 14), t, 5); g.setTransform(1, 0, 0, 1, 0, 0);
  }
  if (cut && over > 0) {
    if (over < .18) { g.globalAlpha = 1 - over / .18; g.fillStyle = C.cream; g.fillRect(RAYA - 9 * (1 - over / .18), AGUA - 520, 18 * (1 - over / .18) + 3, 590); g.globalAlpha = 1; } // el tajo
    mark(g, RAYA + 31, AGUA - 455, 40, pop(over - .55));
  }
  if (!cut) check(g, RAYA + 31, AGUA - 455, 40, pop(over - .25)); // en el mismo sitio que el aspa
  const id = cut ? 'antes' : 'ahora', words = $(id).children;
  let shown = 0;
  DICE[id].forEach(([, from], i) => { const on = s >= from; words[i].style.visibility = on ? '' : 'hidden'; words[i].style.transform = `translateY(${on ? 22 * Math.exp(-22 * (s - from)) : 0}px)`; if (on) shown = i + 1; });
  show(id, shown > 0);
  if (shown) { const last = words[shown - 1]; $(id).style.clipPath = `inset(0 ${Math.max(0, $(id).offsetWidth - last.offsetLeft - last.offsetWidth - 44)}px 0 0)`; }
  $('when').textContent = id;
}

// --- subtítulos: cada trozo, desde que se oye hasta que empieza el siguiente ------------
const SUBS = [[0, .05, 'Soy una voz de ordenador, y a veces', 2.6], [0, 2.6, 'me comía el final de las frases.', 4.74], [0, 4.74, 'Escucha.', 5.75],
  [1, .25, 'Y si me escuchas porque no puedes leer,', 2.74], [1, 2.74, 'ahí te quedas: esperando.', 4.56],
  [2, .7, 'Me hicieron repetir tres frases,', 2.78], [2, 2.78, '24 veces en total.', 4.6], [2, 4.6, 'Se salvaban 5.', 6.7],
  [3, .3, 'Luego me dieron un programa más grande y un ejemplo de cómo hablar.', 4.4], [3, 4.4, 'De otras 24, se salvan 17,', 7.15], [3, 7.15, 'y ninguna se queda a medias.', 9.2],
  [4, .65, 'Las otras siete, a repetir.', 2.45], [4, 3.02, 'Soy la voz de Galivelop, un taller de software.', 9]];
for (const [line, from, text, to] of SUBS) {
  const e = document.createElement('span'); e.textContent = text; e.dataset.read = ''; $('sub').append(e);
  SUBS[SUBS.findIndex((s) => s[2] === text)].push(e, D.lines[line].at + from, D.lines[line].at + to);
}

const wipeIn = (id, k, cut) => { const x = `${100 * k}%`; $(id).style.clipPath = `polygon(0 0,${x} 0,${x} calc(100% - ${cut}px),calc(${x} - ${cut}px) 100%,0 100%)`; };
const slab = (id, t, from, to) => { // se descubre de izquierda a derecha y se recoge por donde vino
  const on = t >= from && t < to; show(id, on); if (!on) return;
  wipeIn(id, ease((t - from) / .3) * (1 - ease((t - to + .3) / .3)), 40);
};
const CHANGES = [K.corte, K.cinco, K.entera, K.cierre];
window.video = { duration: K.fin, poster: 4.5, seek(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; top2.setTransform(1, 0, 0, 1, 0, 0); top2.clearRect(0, 0, W, H);
  const n = t < K.corte ? 1 : t < K.cinco ? 2 : t < K.entera ? 3 : t < K.cierre ? 5 : 6;
  show('t1', n === 1); show('t2', n === 1); show('tag', n === 2 || n === 5); show('antes', false); show('ahora', false); show('logo', false); show('name', false); show('top', n === 6);
  slab('n5', t, V3 + 5.22, V4 + 1.1); slab('n17', t, V4 + 6.2, V4 + 7.9);
  if (n === 1) uno(t); else if (n === 3) filas(t); else if (n === 6) cierre(t); else toma(t, n === 2);
  for (const [, , , , e, a, b] of SUBS) e.style.display = t >= a && t < b ? '' : 'none';
  $('sub').className = t > PLANE ? 'izq' : '';
  const cut = CHANGES.find((c) => Math.abs(t - c) < .27); show('wipe', cut !== undefined); // el plano que tapa el cambio, como en la prueba
  if (cut !== undefined) { const p = (t - cut + .27) / .54, e = p < .5 ? ease(p * 2) : 1, o = p < .5 ? 0 : ease(p * 2 - 1), l = mix(-420, W, o), q = mix(-420, W, e);
    wp.clearRect(0, 0, W, H); paint(wp, [[l, 0], [q + 420, 0], [q, H], [l - 420, H]], '#ce3c71'); }
} };
Promise.all([sea.decode(), $('logo').decode?.(), document.fonts.ready]).then(() => window.video.seek(window.video.poster));
