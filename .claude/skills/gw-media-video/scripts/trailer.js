// Injected by video.mjs after diagram.js: the cinema pieces of window.kit. Pure functions of t, like the rest.
(() => {
  const { clamp, out, inOut } = window.kit;
  const fail = (fn, why) => { throw new Error(`${fn}: ${why}`); };
  const finite = (fn, name, v) => { if (!Number.isFinite(v)) fail(fn, `${name} is ${v}, not a finite number`); };
  const all = (fn, sel) => {
    const list = typeof sel === 'string' ? [...document.querySelectorAll(sel)]
      : sel instanceof Element ? [sel] : [...(sel || [])];
    if (!list.length) fail(fn, `${typeof sel === 'string' ? `"${sel}"` : 'the element list'} finds nothing`);
    return list;
  };
  const tag = (e) => `<${e.localName}${e.id ? `#${e.id}` : ''}${[...e.classList].map((c) => `.${c}`).join('')}>`;
  const laidOut = (e) => e.getClientRects().length > 0;
  const lineage = (e) => (e ? [...lineage(e.parentElement), e] : []);
  // Removes what we wrote, down to the attribute: a frame must not remember that another one was drawn.
  const clear = (e, ...props) => {
    for (const p of props) e.style.removeProperty(p);
    if (e.getAttribute('style') === '') e.removeAttribute('style');
  };
  // The boxes as laid out, with every transform of `list` switched off while they are measured.
  const atRest = (list) => {
    const saved = list.map((e) => e.getAttribute('style'));
    for (const e of list) for (const p of ['transform', 'translate', 'rotate', 'scale']) e.style.setProperty(p, 'none', 'important');
    const rects = list.map((e) => e.getBoundingClientRect());
    list.forEach((e, i) => (saved[i] === null ? e.removeAttribute('style') : e.setAttribute('style', saved[i])));
    return rects;
  };
  // What the CSS transforms of an element do, around its transform-origin placed at (x, y).
  const matrix = (e, rect, x, y) => {
    const s = getComputedStyle(e);
    const [ox, oy] = s.transformOrigin.split(' ').map(parseFloat);
    const list = (v) => (v === 'none' ? [] : v.split(' '));
    const [tx = 0, ty = 0] = list(s.translate).map((v, i) => (v.endsWith('%') ? (parseFloat(v) / 100) * (i ? rect.height : rect.width) : parseFloat(v)));
    const turn = parseFloat(list(s.rotate).at(-1) || '0');
    const [sx = 1, sy = sx] = list(s.scale).map((v) => (v.endsWith('%') ? parseFloat(v) / 100 : Number(v)));
    return new DOMMatrix().translate(x + ox, y + oy).translate(tx, ty).rotate(turn).scale(sx, sy)
      .multiply(new DOMMatrix(s.transform === 'none' ? undefined : s.transform)).translate(-x - ox, -y - oy);
  };

  // The same walk as kit.camera, so that both land on the same rectangle: [x, y, width] in world pixels.
  const view = (t, stops, ease) => {
    finite('layers', 't', t);
    if (!Array.isArray(stops) || !stops.length) fail('layers', 'stops is empty or not a list');
    stops.forEach((s, i) => {
      if (!Array.isArray(s) || s.length !== 5) fail('layers', `stop ${i} is not [from, dur, x, y, width]`);
      ['from', 'dur', 'x', 'y', 'width'].forEach((name, j) => finite('layers', `${name} of stop ${i}`, s[j]));
      if (s[1] < 0) fail('layers', `dur of stop ${i} is ${s[1]}, it cannot be negative`);
      if (s[4] <= 0) fail('layers', `width of stop ${i} is ${s[4]}, it must be above 0`);
    });
    let [x, y, w] = stops[0].slice(2);
    for (const [from, dur, x1, y1, w1] of stops.slice(1)) {
      if (t < from) break;
      // A dur of 0 is a cut at `from`, not 0 / 0.
      const k = ease(dur ? clamp((t - from) / dur) : 1);
      const next = w * (w1 / w) ** k;
      const u = Math.abs(w1 - w) < 1 ? k : (next - w) / (w1 - w);
      [x, y, w] = [x + (x1 - x) * u, y + (y1 - y) * u, next];
    }
    return [x, y, w];
  };

  // Painted area of an <img> inside its box [left, top, width, height] and CSS pixels per natural pixel on each axis.
  // null while the natural size is not known: the engine decodes the images of the page before the first frame.
  const painted = (img, rect) => {
    const [nw, nh] = [img.naturalWidth, img.naturalHeight];
    if (!img.complete || !nw || !nh) return null;
    const s = getComputedStyle(img);
    const px = (p) => parseFloat(s[p]) || 0;
    const left = px('borderLeftWidth') + px('paddingLeft');
    const top = px('borderTopWidth') + px('paddingTop');
    const w = rect.width - left - px('borderRightWidth') - px('paddingRight');
    const h = rect.height - top - px('borderBottomWidth') - px('paddingBottom');
    const [contain, cover] = [Math.min(w / nw, h / nh), Math.max(w / nw, h / nh)];
    const k = { contain, cover, none: 1, 'scale-down': Math.min(1, contain) }[s.objectFit];
    const [kx, ky] = k === undefined ? [w / nw, h / nh] : [k, k];
    const at = s.objectPosition.split(' ').map((v, i) => (v.endsWith('%') ? (parseFloat(v) / 100) * (i ? h - nh * ky : w - nw * kx) : parseFloat(v)));
    const x0 = Math.max(0, at[0]);
    const y0 = Math.max(0, at[1]);
    return { box: [left + x0, top + y0, Math.min(w, at[0] + nw * kx) - x0, Math.min(h, at[1] + nh * ky) - y0], k: [kx, ky] };
  };

  // Rule 2. `s` is the enlargement of the layer; what moves inside the layer counts too, so call layers after it.
  // Not covered: CSS backgrounds, a push (up to 8 % more) and whatever scales the world or its ancestors.
  // An SVG file has no pixels to blur, so it is left alone.
  const sharp = (t, layer, s) => {
    for (const img of [...(layer.localName === 'img' ? [layer] : []), ...layer.querySelectorAll('img')]) {
      const soft = img.closest('[data-soft]');
      if ((soft && layer.contains(soft)) || !laidOut(img) || getComputedStyle(img).visibility === 'hidden' || /\.svg([?#]|$)|^data:image\/svg/i.test(img.currentSrc || img.src)) continue;
      const path = lineage(img);
      const rects = atRest(path);
      const found = painted(img, rects.at(-1));
      if (!found) continue;
      let m = new DOMMatrix();
      for (let i = path.indexOf(layer) + 1; i < path.length; i++) m = m.multiply(matrix(path[i], rects[i], rects[i].x, rects[i].y));
      const times = s * Math.max(found.k[0] * Math.hypot(m.a, m.b), found.k[1] * Math.hypot(m.c, m.d));
      if (times > 1.25 + 1e-6) {
        fail('layers', `${tag(img)} ${(img.getAttribute('src') || '').slice(0, 60)} is enlarged ${times.toFixed(2)} times its pixels at second ${+t.toFixed(3)}, over 1.25: use a larger file or mark it data-soft`);
      }
    }
  };

  // The camera with depth. It writes transform on each layer, as camera does on the world: a transform of the scene's
  // own goes on an element inside the layer. data-depth 1 is the subject; larger is farther, smaller is nearer.
  const layers = (t, sel, stops, ease = inOut) => {
    const [x, y, w] = view(t, stops, ease);
    const W = document.body.clientWidth;
    const H = document.documentElement.clientHeight;
    const D = w / W;
    // How far the centre of the view is from the centre of the frame.
    const X = x + w / 2 - W / 2;
    const Y = y + (w * H) / W / 2 - H / 2;
    for (const world of all('layers', sel)) {
      const list = [...world.children].filter((e) => !e.matches('script,style,template'));
      if (!list.length) fail('layers', `${tag(world)} has no layers`);
      const depths = list.map((e, i) => {
        const raw = e.getAttribute('data-depth');
        const name = `child ${i + 1} ${tag(e)}`;
        if (raw === null) fail('layers', `${name} has no data-depth`);
        const d = raw.trim() ? Number(raw) : NaN;
        if (!(Number.isFinite(d) && d > 0)) fail('layers', `data-depth "${raw}" of ${name} is not a finite positive number`);
        // Rule 3: the camera does not go through a layer.
        if (D + d - 1 <= 0.1 + 1e-9) fail('layers', `the camera goes through ${name} at second ${+t.toFixed(3)}: width / frame + data-depth - 1 is ${(D + d - 1).toFixed(3)}, it must be above 0.1`);
        return d;
      });
      list.forEach((e, i) => {
        e.style.transformOrigin = '0 0';
        // A hidden scene has no boxes to measure.
        if (!laidOut(e)) { e.style.removeProperty('transform'); return; }
        const rects = atRest([...lineage(world), e]);
        const [at, box] = rects.slice(-2);
        const d = depths[i];
        const s = d / (D + d - 1);
        const tx = (W / 2) * (1 - s) - X / (D + d - 1);
        const ty = (H / 2) * (1 - s) - Y / (D + d - 1);
        // The formula is in world pixels and the transform in the layer's own: (l, u) is where the layer is drawn.
        const [l, u] = [box.x - at.x, box.y - at.y];
        e.style.transform = `translate(${tx + (s - 1) * l}px, ${ty + (s - 1) * u}px) scale(${s})`;
        // Rule 1. The box of the layer is what is measured, or the picture itself when the layer is an <img>.
        if (e.hasAttribute('data-fill') && getComputedStyle(e).visibility !== 'hidden') {
          const [bx, by, bw, bh] = (e.localName === 'img' && painted(e, box)?.box) || [0, 0, box.width, box.height];
          const left = at.x + tx + s * (l + bx);
          const top = at.y + ty + s * (u + by);
          const gaps = [['left', left], ['top', top], ['right', W - left - s * bw], ['bottom', H - top - s * bh]]
            .filter(([, gap]) => gap > 0.5).map(([side]) => side);
          if (gaps.length) fail('layers', `the data-fill layer ${tag(e)} leaves the ${gaps.join(', ')} of the frame uncovered at second ${+t.toFixed(3)}`);
        }
        sharp(t, e, s);
      });
    }
  };

  // A short camera push on each hit: in at once, back softly. It writes the CSS `scale` and `translate` properties, which
  // add to any `transform`, so call it after camera, layers or show, and once per element (a second call replaces it).
  // It only enlarges, so it opens no gap; its extra enlargement is not counted by the 1.25 rule of layers.
  const push = (t, sel, hits, { amount = 0.04, dur = 0.4 } = {}) => {
    finite('push', 't', t);
    finite('push', 'amount', amount);
    finite('push', 'dur', dur);
    if (amount < 0 || amount > 0.08) fail('push', `amount is ${amount}, it goes from 0 to 0.08`);
    if (dur < 0.2) fail('push', `dur is ${dur}, it lasts 0.2 s or more`);
    if (!Array.isArray(hits) || !hits.length) fail('push', 'hits is empty or not a list');
    hits.forEach((h, i) => {
      finite('push', `hit ${i}`, h);
      if (i && h < hits[i - 1]) fail('push', `hits are not in order: ${h} comes after ${hits[i - 1]}`);
      if (i && h - hits[i - 1] < dur - 1e-9) fail('push', `the hits at ${hits[i - 1]} and ${h} overlap: each lasts ${dur} s`);
    });
    const hit = hits.find((h) => t >= h && t < h + dur);
    const a = hit === undefined ? 1 : 1 + amount * (1 - out((t - hit) / dur));
    const [cx, cy] = [document.body.clientWidth / 2, document.documentElement.clientHeight / 2];
    for (const e of all('push', sel)) {
      if (a === 1 || !laidOut(e)) { clear(e, 'scale', 'translate'); continue; }
      const path = lineage(e);
      const rects = atRest(path);
      const rect = rects.pop();
      // The centre of the frame as the parent sees it, undoing what moves the ancestors.
      let m = new DOMMatrix();
      rects.forEach((r, i) => { m = m.multiply(matrix(path[i], r, r.x, r.y)); });
      const c = new DOMPoint(cx, cy).matrixTransform(m.inverse());
      const [ox, oy] = getComputedStyle(e).transformOrigin.split(' ').map(parseFloat);
      e.style.scale = String(a);
      e.style.translate = `${(1 - a) * (c.x - rect.x - ox)}px ${(1 - a) * (c.y - rect.y - oy)}px`;
    }
  };

  Object.assign(window.kit, { layers, push });
})();
