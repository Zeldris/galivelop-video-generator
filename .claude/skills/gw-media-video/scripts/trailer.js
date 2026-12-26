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
  // push signs its writing in the same style attribute, so that a `scale` or `translate` of the scene is never taken for its own.
  // Not inherited, so that signing does not restyle the whole scene.
  CSS.registerProperty({ name: '--push', syntax: '*', inherits: false });
  const written = (e) => `${e.style.scale} ${e.style.translate}`;
  const unpush = (e) => { if (e.style.getPropertyValue('--push') === written(e)) clear(e, 'scale', 'translate', '--push'); };
  // Reads the layout with no push and nothing hidden by kit.scenes in `list` or around it, whatever was called first.
  const bare = (list, read) => {
    const undo = [...new Set(list.flatMap(lineage))].filter((e) => e.style.display === 'none' || e.style.getPropertyValue('--push')).map((e) => {
      const css = e.style.cssText;
      unpush(e);
      if (e.style.display === 'none') e.style.removeProperty('display');
      return () => { e.style.cssText = css; };
    });
    try { return read(); } finally { undo.forEach((f) => f()); }
  };
  // Sum of computed lengths. They are the laid out ones, before any transform.
  const px = (fn, e, ...props) => props.reduce((sum, p) => {
    const v = getComputedStyle(e)[p];
    finite(fn, `${p} of ${tag(e)}, "${v}",`, parseFloat(v));
    return sum + parseFloat(v);
  }, 0);
  // The border box, and where the content starts in it and its size.
  const sizes = (fn, e) => {
    const [x, y] = [px(fn, e, 'borderLeftWidth', 'paddingLeft'), px(fn, e, 'borderTopWidth', 'paddingTop')];
    const [ex, ey] = [x + px(fn, e, 'borderRightWidth', 'paddingRight'), y + px(fn, e, 'borderBottomWidth', 'paddingBottom')];
    const [w, h] = [px(fn, e, 'width'), px(fn, e, 'height')];
    return getComputedStyle(e).boxSizing === 'border-box' ? { x, y, w: w - ex, h: h - ey, W: w, H: h } : { x, y, w, h, W: w + ex, H: h + ey };
  };
  // What `rotate`, `scale` and `transform` do, one element after another. Only the directions are right (see `along`):
  // positions come from getBoundingClientRect, whose centre is the centre of the element even when it is turned.
  const turned = (fn, list) => list.reduce((m, e) => {
    const s = getComputedStyle(e);
    const [r, [sx, sy = sx]] = [s.rotate === 'none' ? 0 : parseFloat(s.rotate), s.scale === 'none' ? [1] : s.scale.split(' ').map(Number)];
    const own = new DOMMatrix().rotate(r).scale(sx, sy).multiply(new DOMMatrix(s.transform));
    if (!own.is2D || !Number.isFinite(own.a + own.b + own.c + own.d)) fail(fn, `${tag(e)} has a 3D transform: only flat ones are understood`);
    return m.multiply(own);
  }, new DOMMatrix());
  const along = (m, x, y) => new DOMPoint(x, y, 0, 0).matrixTransform(m);
  const middle = (e) => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };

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

  // A computed length: `10px`, `50%` or `calc(100% - 10px)`, with the percentage taken of `whole`.
  const length = (v, whole) => {
    const term = /([+-]\s*)?[\d.]+(e[+-]?\d+)?(px|%)/g;
    if (v.replace(term, '').replace(/^calc\(\s*\)$/, '')) return NaN;
    return v.match(term).reduce((sum, u) => sum + parseFloat(u.replace(/\s/g, '')) * (u.endsWith('%') ? whole / 100 : 1), 0);
  };
  // Reads the box of an <img> now and hands `use` its painted area [left, top, width, height] and the CSS pixels per
  // natural pixel on each axis. One whose file is still on its way is left alone: the engine waits for it and calls
  // seek again, and then it is judged with everything in its place.
  const picture = (img, use) => {
    const [nw, nh] = [img.naturalWidth, img.naturalHeight];
    if (!img.complete || !nw || !nh) return;
    const { x, y, w, h } = sizes('layers', img);
    const { objectFit, objectPosition } = getComputedStyle(img);
    const [contain, cover] = [Math.min(w / nw, h / nh), Math.max(w / nw, h / nh)];
    const k = { contain, cover, none: 1, 'scale-down': Math.min(1, contain) }[objectFit];
    const [kx, ky] = k === undefined ? [w / nw, h / nh] : [k, k];
    const [ax, ay] = objectPosition.match(/calc\(.*?\)|\S+/g).map((v, i) => length(v, i ? h - nh * ky : w - nw * kx));
    finite('layers', `object-position of ${tag(img)}, "${objectPosition}",`, ax + ay);
    const [x0, y0] = [Math.max(0, ax), Math.max(0, ay)];
    use([x + x0, y + y0, Math.min(w, ax + nw * kx) - x0, Math.min(h, ay + nh * ky) - y0], [kx, ky]);
  };

  // Rule 1. `m` is all that turns or scales the layer on screen. The corners of the frame, seen from the layer, must fall
  // inside its box, or inside the picture itself when the layer is an <img>.
  const covers = (t, e, m) => {
    const [W, H] = [document.body.clientWidth, document.documentElement.clientHeight];
    const size = sizes('layers', e);
    const [cx, cy] = middle(e);
    const corners = [[0, 0], [W, 0], [0, H], [W, H]].map(([x, y]) => along(m.inverse(), x - cx, y - cy)).map((p) => [p.x + size.W / 2, p.y + size.H / 2]);
    const [ex, ey] = [0.5 / Math.hypot(m.a, m.b), 0.5 / Math.hypot(m.c, m.d)];
    const judge = ([x, y, w, h]) => {
      // Written so that a layer scaled to nothing, whose corners are NaN, does not cover.
      const gaps = Object.entries({
        left: ([a]) => a >= x - ex, top: ([, b]) => b >= y - ey, right: ([a]) => a <= x + w + ex, bottom: ([, b]) => b <= y + h + ey,
      }).filter(([, inside]) => !corners.every(inside)).map(([side]) => side);
      if (gaps.length) fail('layers', `the data-fill layer ${tag(e)} leaves the ${gaps.join(', ')} of the frame uncovered at second ${+t.toFixed(3)}: make it larger, or keep still what holds the world (kit.show moves it 28 px unless y is 0)`);
    };
    if (e.localName === 'img') picture(e, judge); else judge([0, 0, size.W, size.H]);
  };

  // Rule 2. `s` is the enlargement of the layer; what scales inside the layer counts too, so call layers after it.
  // Not covered: CSS backgrounds, a push (up to 8 % more) and whatever scales the world or its ancestors.
  const sharp = (t, layer, img, s) => {
    const path = lineage(img);
    const m = turned('layers', path.slice(path.indexOf(layer) + 1));
    picture(img, (_, k) => {
      const times = s * Math.max(k[0] * Math.hypot(m.a, m.b), k[1] * Math.hypot(m.c, m.d));
      if (times > 1.25 + 1e-6) {
        fail('layers', `${tag(img)} ${(img.getAttribute('src') || '').slice(0, 60)} is enlarged ${times.toFixed(2)} times its pixels at second ${+t.toFixed(3)}, over 1.25: use a larger file or mark it data-soft`);
      }
    });
  };
  // An SVG file has no pixels to blur, so it is left alone.
  const drawings = (layer) => [...(layer.localName === 'img' ? [layer] : []), ...layer.querySelectorAll('img')].filter((img) => {
    const soft = img.closest('[data-soft]');
    return !(soft && layer.contains(soft)) && laidOut(img) && getComputedStyle(img).visibility !== 'hidden'
      && !/\.svg([?#]|$)|^data:image\/svg/i.test(img.currentSrc || img.src);
  });

  // The layers of a world as [element, depth]. Only what can be measured simply is accepted.
  const read = (world) => {
    if (!(world instanceof HTMLElement)) fail('layers', `the world ${tag(world)} is not an HTML element: use a <div>, with each layer in its own <svg> or element`);
    if (getComputedStyle(world).position === 'static') fail('layers', `the world ${tag(world)} has position: static: make it relative or absolute`);
    const list = [...world.children].filter((e) => !e.matches('script,style,template'));
    if (!list.length) fail('layers', `${tag(world)} has no layers`);
    const lost = [...world.querySelectorAll('[data-depth],[data-fill]')].find((e) => e.parentElement !== world);
    if (lost) fail('layers', `${tag(lost)} has data-depth or data-fill but is not a direct child of ${tag(world)}`);
    return list.map((e, i) => {
      const raw = e.getAttribute('data-depth');
      const name = `child ${i + 1} ${tag(e)}`;
      if (raw === null) fail('layers', `${name} has no data-depth`);
      const d = raw.trim() ? Number(raw) : NaN;
      if (!(Number.isFinite(d) && d > 0)) fail('layers', `data-depth "${raw}" of ${name} is not a finite positive number`);
      const css = getComputedStyle(e);
      if (css.position !== 'absolute') fail('layers', `${name} has position: ${css.position}: a layer is position: absolute`);
      for (const p of ['scale', 'translate', 'rotate']) if (css[p] !== 'none') fail('layers', `${name} has its own ${p}: put it on an element inside the layer`);
      return [e, d];
    });
  };

  // The camera with depth. It writes transform on each layer, as camera does on the world: a transform of the scene's
  // own goes on an element inside the layer. data-depth 1 is the subject; larger is farther, smaller is nearer.
  // Before or after kit.scenes is the same; rules 1 and 2 look only at what is shown when it is called, so call it after
  // whatever moves the scene or the drawings.
  const layers = (t, sel, stops, ease = inOut) => {
    const [x, y, w] = view(t, stops, ease);
    const W = document.body.clientWidth;
    const H = document.documentElement.clientHeight;
    const D = w / W;
    // How far the centre of the view is from the centre of the frame.
    const X = x + w / 2 - W / 2;
    const Y = y + (w * H) / W / 2 - H / 2;
    const list = all('layers', sel).flatMap((world) => read(world).map(([e, d], i) => {
      // Rule 3: the camera does not go through a layer.
      if (D + d - 1 <= 0.1 + 1e-9) fail('layers', `the camera goes through child ${i + 1} ${tag(e)} at second ${+t.toFixed(3)}: width / frame + data-depth - 1 is ${(D + d - 1).toFixed(3)}, it must be above 0.1`);
      return { world, e, d, s: d / (D + d - 1) };
    }));
    const shown = list.filter(({ e }) => laidOut(e)).map((l) => ({ ...l, imgs: drawings(l.e) }));
    // Where each layer is drawn in the world; null if a style sheet hides it.
    const at = bare(list.map(({ e }) => e), () => list.map(({ world, e }) => (laidOut(e)
      ? [px('layers', e, 'left', 'marginLeft') + px('layers', world, 'borderLeftWidth'), px('layers', e, 'top', 'marginTop') + px('layers', world, 'borderTopWidth')] : null)));
    list.forEach(({ e, d, s }, i) => {
      e.style.transformOrigin = '0 0';
      if (!at[i]) { e.style.removeProperty('transform'); return; }
      // The formula is in world pixels and the transform in the layer's own.
      const [tx, ty] = [(W / 2) * (1 - s) - X / (D + d - 1), (H / 2) * (1 - s) - Y / (D + d - 1)];
      e.style.transform = `translate(${tx + (s - 1) * at[i][0]}px, ${ty + (s - 1) * at[i][1]}px) scale(${s})`;
    });
    bare(shown.flatMap(({ e, imgs }) => [e, ...imgs]), () => {
      for (const { world, e, s, imgs } of shown) {
        if (e.hasAttribute('data-fill') && getComputedStyle(e).visibility !== 'hidden') covers(t, e, turned('layers', lineage(world)).scale(s));
        for (const img of imgs) sharp(t, e, img, s);
      }
    });
  };

  // A short camera push on each hit: in at once, back softly. It writes the CSS `scale` and `translate` properties, which
  // add to any `transform`. For the world or a wrapper of the scene, never a layer of `layers`; it and the scenes are
  // position: absolute. Before or after kit.scenes and layers is the same; call it after camera, show or whatever else
  // moves the element or what holds it, and once per element (a second call replaces it). It only enlarges, so it opens
  // no gap, and the rules of layers do not count it.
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
    // The last one already started, with a margin for a t that falls a rounding short of it.
    const hit = hits.findLast((h) => t >= h - 1e-6);
    const a = hit === undefined ? 1 : 1 + amount * (1 - out(clamp((t - hit) / dur)));
    const list = all('push', sel);
    for (const e of list) {
      if (!(e instanceof HTMLElement)) fail('push', `${tag(e)} is not an HTML element: push the element that holds its <svg>`);
      if (e.hasAttribute('data-depth')) fail('push', `${tag(e)} is a layer: push its world, or an element inside the layer`);
      unpush(e);
      // In the flow, the scenes that kit.scenes hides would move it while it is measured, and a static one would become
      // the containing block of what it holds only during the hit.
      const { position } = getComputedStyle(e);
      if (position !== 'absolute' && position !== 'fixed') fail('push', `${tag(e)} has position: ${position}: make it position: absolute`);
      for (const p of ['scale', 'translate']) if (getComputedStyle(e)[p] !== 'none') fail('push', `${tag(e)} has its own ${p}: wrap it in an element and push that one`);
    }
    if (a === 1) return;
    const moves = bare(list, () => list.map((e) => {
      const up = turned('push', lineage(e.parentElement));
      // Nothing to see: hidden by a style sheet, or inside something scaled to 0.
      if (!laidOut(e) || !up.inverse().is2D) return null;
      // From the transform-origin of the element to the centre of the frame, as its parent sees it.
      const { W, H } = sizes('push', e);
      const [ox, oy] = getComputedStyle(e).transformOrigin.split(' ').map(parseFloat);
      const [mx, my] = middle(e);
      const c = along(up.inverse(), document.body.clientWidth / 2 - mx, document.documentElement.clientHeight / 2 - my);
      const v = new DOMPoint(W / 2 - ox, H / 2 - oy).matrixTransform(turned('push', [e]));
      return [c.x + v.x, c.y + v.y];
    }));
    list.forEach((e, i) => {
      if (!moves[i]) return;
      e.style.scale = String(a);
      e.style.translate = moves[i].map((v) => `${(1 - a) * v}px`).join(' ');
      e.style.setProperty('--push', written(e));
    });
  };

  // The light of a layer: it writes `opacity`. stops: [[from, dur, opacity], ...], walked as in kit.camera: the first one is
  // the starting value. Not on an element that kit.show also moves, since show writes opacity too: wrap it.
  const light = (t, sel, stops) => {
    finite('light', 't', t);
    if (!Array.isArray(stops) || !stops.length) fail('light', 'stops is empty or not a list');
    let end = -Infinity;
    stops.forEach((s, i) => {
      if (!Array.isArray(s) || s.length !== 3) fail('light', `stop ${i} is not [from, dur, opacity]`);
      const [from, dur, opacity] = s;
      ['from', 'dur', 'opacity'].forEach((name, j) => finite('light', `${name} of stop ${i}`, s[j]));
      if (dur < 0) fail('light', `dur of stop ${i} is ${dur}, it cannot be negative`);
      if (opacity < 0 || opacity > 1) fail('light', `opacity of stop ${i} is ${opacity}, it goes from 0 to 1`);
      // Rule 4: no flashes. The margin is for a dur that comes from a subtraction.
      if (i && dur < 0.35 - 1e-9) fail('light', `dur of stop ${i} is ${dur}: a change of light lasts 0.35 s or more`);
      if (i && from < stops[i - 1][0]) fail('light', `stops are not in order: stop ${i} at ${from} comes after ${stops[i - 1][0]}`);
      if (from < end - 1e-9) fail('light', `stop ${i} starts at ${from}, before the previous one ends at ${+end.toFixed(3)}`);
      // The first one has no duration: it is the value held until the second one starts.
      end = i ? from + dur : from;
    });
    let v = stops[0][2];
    for (const [from, dur, to] of stops.slice(1)) {
      if (t < from) break;
      v += (to - v) * inOut(clamp((t - from) / dur));
    }
    for (const e of all('light', sel)) e.style.opacity = String(v);
  };

  // Randomness with a seed: from whole numbers, always the same number in [0, 1).
  const random = (...keys) => {
    let h = 0x9e3779b9;
    for (const k of keys) {
      h = Math.imul(h ^ k, 0x85ebca6b);
      h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
      h ^= h >>> 16;
    }
    return (h >>> 0) / 2 ** 32;
  };
  const mix = (a, b, k) => a + (b - a) * k;
  const smooth = (x) => { const k = clamp(x); return k * k * (3 - 2 * k); };
  const TAU = 2 * Math.PI;
  // Smooth noise in [0, 1) for the points from x0 to x1 and y0 to y1. Each knot changes in its own time, so that the
  // whole never breathes at once.
  const noise = (seed, x0, x1, y0, y1, z) => {
    const [X, Y] = [Math.floor(x0), Math.floor(y0)];
    const [nx, ny] = [Math.floor(x1) - X + 2, Math.floor(y1) - Y + 2];
    const knots = new Float32Array(nx * ny);
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const own = z + random(...seed, X + i, Y + j);
        const n = Math.floor(own);
        knots[j * nx + i] = mix(random(...seed, X + i, Y + j, n), random(...seed, X + i, Y + j, n + 1), smooth(own - n));
      }
    }
    // Asked for every point of a grid: no arrays in here.
    return (x, y) => {
      const i = Math.floor(x);
      const j = Math.floor(y);
      const u = (x - i) * (x - i) * (3 - 2 * (x - i));
      const v = (y - j) * (y - j) * (3 - 2 * (y - j));
      const at = (j - Y) * nx + i - X;
      const top = knots[at] + (knots[at + 1] - knots[at]) * u;
      return top + (knots[at + nx] + (knots[at + nx + 1] - knots[at + nx]) * u - top) * v;
    };
  };

  // A soft spot of radius 1, from [[offset, opacity], ...], and how it is stamped: stretched to rx × ry (ry along `angle`,
  // 0 is down). Below a pixel it fades instead of shrinking, or it would blink from one pixel to the next.
  const spot = (g, [r, gr, b], profile) => {
    const fill = g.createRadialGradient(0, 0, 0, 0, 0, 1);
    for (const [at, a] of profile) fill.addColorStop(at, `rgb(${r} ${gr} ${b} / ${a})`);
    return fill;
  };
  const stamp = (g, x, y, rx, ry, angle, alpha) => {
    const [w, h] = [Math.max(1, rx), Math.max(1, ry)];
    const a = clamp(alpha * (rx / w) * (ry / h));
    if (a < 0.002) return;
    const [c, s] = [Math.cos(angle), Math.sin(angle)];
    g.setTransform(c * w, s * w, -s * h, c * h, x, y);
    g.globalAlpha = a;
    g.fillRect(-1, -1, 2, 2);
  };
  const GLOW = [[0, 1], [0.2, 0.72], [0.45, 0.28], [0.7, 0.07], [1, 0]];
  // How many there are, by width, with the last one half there: a changing `amount` makes none pop.
  const crowd = (n, each) => { for (let i = 0; i < n; i++) each(i, Math.min(1, n - i)); };
  const wrap = (x, span) => x - Math.floor(x / span) * span;

  // Paints a small grid of opacities over the whole canvas. The smoothing of the canvas itself is five times slower or
  // shows the grid, and its steps would show in a dark sky: here each pixel rounds up or down by a fixed grain.
  let sheet;
  const GRAIN = Int32Array.from({ length: 64 * 64 }, (_, i) => random(7, i) * 65536);
  // Weights of the four neighbours of a point at `u` between the two in the middle.
  const spline = (u) => [(1 - u) ** 3 / 6, (3 * u ** 3 - 6 * u ** 2 + 4) / 6, (-3 * u ** 3 + 3 * u ** 2 + 3 * u + 1) / 6, u ** 3 / 6];
  // The two loops that run for every pixel, apart so that the browser compiles them well.
  const stretch = (full, line, left, part) => {
    for (let i = 0; i < full.length; i++) {
      const v = line[left[i]];
      full[i] = v + (Math.imul(line[left[i] + 1] - v, part[i]) >> 6);
    }
  };
  const paint = (pixels, at, full, color, grain) => {
    for (let i = 0; i < full.length; i++) pixels[at + i] = color | (((full[i] + GRAIN[grain | (i & 63)]) >> 16) << 24);
  };
  const enlarge = (g, grid, cols, rows, W, H, [r, gr, b], k) => {
    if (sheet?.width !== W || sheet.height !== H) sheet = new ImageData(W, H);
    const pixels = new Int32Array(sheet.data.buffer);
    const [color] = new Int32Array(new Uint8ClampedArray([r, gr, b, 0]).buffer);
    const wide = cols * 2;
    const rough = new Float32Array(rows * wide);
    for (let i = 0; i < wide; i++) {
      const x = (i + 0.5) / 2 - 0.5;
      const w = spline(x - Math.floor(x));
      const from = [0, 1, 2, 3].map((n) => clamp(Math.floor(x) - 1 + n, 0, cols - 1));
      for (let j = 0; j < rows; j++) for (let n = 0; n < 4; n++) rough[j * wide + i] += w[n] * grid[j * cols + from[n]];
    }
    // Whole numbers from here on, 65536 to a step of opacity: this runs for every pixel.
    const line = new Int32Array(wide + 1);
    // Where each pixel falls in the line, and between which two points.
    const left = new Uint16Array(W);
    const part = new Int32Array(W);
    for (let i = 0; i < W; i++) {
      const x = clamp(((i + 0.5) / H) * rows * 2 - 0.5, 0, wide - 1);
      left[i] = Math.floor(x);
      part[i] = (x - left[i]) * 64;
    }
    const full = new Int32Array(W);
    // Two rows at a time: between them the fog changes less than the grain.
    for (let j = 0; j < H; j += 2) {
      const y = ((j + 1) / H) * rows - 0.5;
      const [w0, w1, w2, w3] = spline(y - Math.floor(y)).map((w) => w * 255 * 65536 * k);
      const [r0, r1, r2, r3] = [-1, 0, 1, 2].map((n) => clamp(Math.floor(y) + n, 0, rows - 1) * wide);
      for (let i = 0; i < wide; i++) line[i] = w0 * rough[r0 + i] + w1 * rough[r1 + i] + w2 * rough[r2 + i] + w3 * rough[r3 + i];
      line[wide] = line[wide - 1];
      stretch(full, line, left, part);
      paint(pixels, j * W, full, color, (j & 63) << 6);
      if (j + 1 < H) paint(pixels, (j + 1) * W, full, color, ((j + 1) & 63) << 6);
    }
    g.putImageData(sheet, 0, 0);
  };

  // Each kind draws second t in units of the canvas height H; `a` is width / height, `rgb` the colour, `k` the fade.
  // What leaves the frame wraps out of sight, or is born again somewhere else.
  const kinds = {
    dust: {
      color: '#ffe6bf',
      draw(g, { t, a, H, amount, wind, rgb, k, seed }) {
        g.fillStyle = spot(g, rgb, GLOW);
        crowd(80 * amount * a, (i, there) => {
          const r = (n) => random(...seed, i, n);
          // Mostly far and small; a few near, large and out of focus.
          const near = r(0) ** 3;
          const size = mix(0.0026, 0.028, near) * mix(0.7, 1.3, r(1));
          const m = size + 0.03;
          const sway = (n, s) => 0.022 * Math.sin(t * s * mix(0.6, 1.4, r(n)) + TAU * r(n + 1));
          const x = wrap(r(2) * (a + 2 * m) + t * (mix(-0.008, 0.008, r(3)) + wind * mix(0.05, 0.16, near)), a + 2 * m) - m + sway(4, 0.5);
          const y = wrap(r(6) * (1 + 2 * m) + t * mix(-0.012, 0.005, r(7)) * mix(0.7, 1.8, near), 1 + 2 * m) - m + sway(8, 0.4);
          const twinkle = 0.68 + 0.32 * Math.sin(t * mix(0.7, 2.2, r(10)) + TAU * r(11));
          stamp(g, x * H, y * H, size * H, size * H, 0, k * there * twinkle * mix(1, 0.2, near ** 0.4) * mix(0.45, 1, r(12)));
        });
      },
    },
    fog: {
      color: '#a8b9d0',
      // Worked out on a small grid and enlarged: it has nothing sharp to lose.
      draw(g, { t, a, W, H, amount, wind, rgb, k, seed }) {
        const rows = 72;
        const cols = Math.ceil(rows * a);
        const grid = new Float32Array(rows * cols);
        // Two banks, far and near: scale, speed with the wind, how fast it changes, layers of detail.
        [[1.5, 0.035, 0.05, 3], [0.85, 0.11, 0.07, 4]].forEach(([scale, speed, change, details], n) => {
          const dx = -t * wind * speed + 0.03 * Math.sin(t * 0.13 + n * 2);
          const own = (o, f, x, y) => noise([...seed, n, o], (dx - x) * f, (dx + a + x + 0.1) * f, -y * f, (2 + y) * f, t * change * 1.5 ** Math.max(0, o));
          const octaves = Array.from({ length: details }, (_, o) => own(o, scale * 2 ** o, 0.3, 0.5));
          const [bendX, bendY] = [own(-1, 2, 0, 0), own(-2, 2, 0, 0)];
          for (let j = 0, at = 0; j < rows; j++) {
            const y = (j + 0.5) / rows;
            const low = mix(0.08, 0.8, smooth((y - 0.1) / 0.95)) * amount;
            for (let i = 0; i < cols; i++, at++) {
              // Banks lie flat, bent by a slower noise so that they curl.
              const x = (i + 0.5) / rows + dx;
              const bx = x + 0.5 * (bendX(x * 2, y * 4) - 0.5);
              const by = y * 2 + 0.9 * (bendY(x * 2, y * 4) - 0.5);
              let sum = 0.12 * (y - 0.5) - 0.26;
              for (let o = 0, weight = 0.52, f = scale; o < details; o++, weight *= 0.48, f *= 2) sum += weight * octaves[o](bx * f, by * f);
              grid[at] = 1 - (1 - grid[at]) * (1 - smooth(sum / 0.5) * low);
            }
          }
        });
        enlarge(g, grid, cols, rows, W, H, rgb, k);
      },
    },
    rain: {
      color: '#c4d4ea',
      draw(g, { t, a, H, amount, wind, rgb, k, seed }) {
        const lean = wind * 0.42;
        const tilt = Math.hypot(1, lean);
        // Where it is thicker: gusts that cross the frame.
        const gust = noise([...seed, 9], -3, (a + 3) * 1.6, 0, 1, t * 0.5);
        g.fillStyle = `rgb(${rgb.join(' ')})`;
        // A streak is a long lozenge, so its ends fade by themselves; the near ones are several, one inside another, and so
        // out of focus. [how many, seconds to fall, half length, half width, opacity, lozenges]
        [[260, 1.05, 0.024, 0.0008, 0.32, 1], [75, 0.7, 0.052, 0.0013, 0.4, 1], [10, 0.46, 0.12, 0.0046, 0.065, 4]].forEach(([n, fall, len, wide, alpha, nested], depth) => {
          const from = -0.05 - Math.max(0, lean) * 1.2;
          const span = a + 0.1 + Math.abs(lean) * 1.2;
          crowd(n * amount * span, (i, there) => {
            const own = (m) => random(...seed, depth, i, m);
            const time = t / (fall * mix(0.85, 1.2, own(0))) + own(1);
            const drop = Math.floor(time);
            const r = (m) => random(...seed, depth, i, m, drop);
            const l = len * mix(0.7, 1.3, r(2));
            const y = mix(-l, 1 + l, time - drop);
            const x = from + r(3) * span + lean * y;
            g.globalAlpha = clamp(k * there * alpha * mix(0.4, 1.3, r(4)) * mix(0.12, 1.5, smooth(gust(x * 1.6, 0.5))));
            for (let m = 1; m <= nested; m++) {
              const [w, h] = [(wide * tilt * m * H) / nested, l * mix(0.6, 1, m / nested) * H];
              const streak = new Path2D();
              for (const [u, v] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) streak.lineTo(x * H + u * w + lean * v * h, y * H + v * h);
              g.fill(streak);
            }
          });
        });
      },
    },
    sparks: {
      color: '#ff8426',
      draw(g, { t, a, H, amount, wind, rgb, k, seed }) {
        g.globalCompositeOperation = 'lighter';
        // The halo is the same for all: painted once, then copied.
        const halo = new OffscreenCanvas(64, 64);
        const h = halo.getContext('2d', { willReadFrequently: true });
        h.fillStyle = spot(h, rgb, GLOW);
        stamp(h, 32, 32, 32, 32, 0, 1);
        crowd(95 * amount * (a + 0.2), (i, there) => {
          const own = (m) => random(...seed, i, m);
          const life = mix(2.6, 5.5, own(0));
          const time = t / life + own(1);
          const birth = Math.floor(time);
          const r = (m) => random(...seed, i, m, birth);
          const near = r(2) ** 6;
          const rise = mix(0.3, 1.25, r(3) ** 1.3);
          const x0 = r(4) * (a + 0.2) - 0.1;
          const place = (age) => {
            // Fast at first and then slower, as the air stops it.
            const up = (1 - Math.exp(-2.4 * age)) / (1 - Math.exp(-2.4));
            const waver = (n, s) => Math.sin(age * life * s * mix(0.7, 1.3, r(n)) + TAU * r(n + 1)) - Math.sin(TAU * r(n + 1));
            const x = x0 + mix(-0.06, 0.06, r(5)) * age + wind * 0.5 * age ** 1.4 * rise + age * (0.035 * waver(6, 1.5) + 0.012 * waver(8, 4.2));
            return [x, 1.04 - rise * up];
          };
          const age = time - birth;
          const [x, y] = place(age);
          // Drawn as long as it travels while a film shutter is open.
          const [px0, py0] = place(Math.max(0, age - 1 / 48 / life));
          const [vx, vy] = [x - px0, y - py0];
          const heat = 1 - age;
          const flicker = 0.85 + 0.15 * Math.sin(t * mix(4, 9, r(10)) + TAU * r(11));
          const alpha = k * there * flicker * smooth(heat * 1.5) * mix(0.5, 1, r(12));
          // White hot, then its colour, then a dull ember.
          const white = 0.75 * smooth((heat - 0.45) / 0.55);
          const dull = mix(0.45, 1, smooth(heat * 2));
          const core = rgb.map((c, n) => Math.round(mix(c * mix(1, dull, n / 2 + 0.3 * (n === 0)), 255, white)));
          const size = mix(0.0017, 0.0036, r(13)) * mix(0.6, 1, heat) * (1 + 2.5 * near);
          const far = size * 8 * H;
          g.setTransform(1, 0, 0, 1, 0, 0);
          g.globalAlpha = alpha * 0.3 * mix(1, 0.6, near);
          g.drawImage(halo, x * H - far, y * H - far, far * 2, far * 2);
          g.fillStyle = spot(g, core, GLOW);
          const long = size * 1.6 + Math.hypot(vx, vy) * 0.8;
          stamp(g, x * H, y * H, size * 1.6 * H, long * H, Math.atan2(-vx, vy), alpha * mix(1, 0.45, near));
        });
      },
    },
  };

  // Any CSS colour as [red, green, blue, opacity]. A canvas ignores one it does not understand, and keeps the one it had.
  const rgba = (color, own) => {
    const g = new OffscreenCanvas(1, 1).getContext('2d', { willReadFrequently: true });
    const read = ['#000', '#fff'].map((before) => { own.fillStyle = before; own.fillStyle = color; return own.fillStyle; });
    if (typeof color !== 'string' || read[0] !== read[1]) fail('ambient', `color is ${typeof color === 'string' ? `"${color}"` : color}, not a CSS colour`);
    [g.fillStyle] = read;
    g.fillRect(0, 0, 1, 1);
    const [r, gr, b, a] = g.getImageData(0, 0, 1, 1).data;
    return [r, gr, b, a / 255];
  };

  // Air over a scene, in a <canvas> laid over it: dust, fog, rain or sparks. One kind per canvas: each call clears it and
  // draws second t, at the size of its box before any transform. `amount`, `wind` and `seed` stay the same for the whole
  // scene, since where everything is comes from them and t. Before or after kit.scenes is the same: a canvas that scenes
  // hides is measured and drawn as if shown, because scenes may be about to show it, so its frame is right in any order.
  // It costs its time there too; before `from` and from `to` on it costs almost nothing. One hidden by a style sheet is skipped.
  const sized = new WeakSet();
  const ambient = (t, sel, kind, opts = {}) => {
    finite('ambient', 't', t);
    if (!Object.hasOwn(kinds, kind)) fail('ambient', `kind is ${typeof kind === 'string' ? `"${kind}"` : String(kind)}, it is one of ${Object.keys(kinds).join(', ')}`);
    if (typeof opts !== 'object' || !opts) fail('ambient', `the options are ${opts}, not { amount, wind, color, seed, from, to }`);
    const { amount = 0.5, wind = 0, color = kinds[kind].color, seed = 1, from = 0, to = Infinity, ...rest } = opts;
    const [unknown] = Object.keys(rest);
    if (unknown) fail('ambient', `there is no option "${unknown}": they are amount, wind, color, seed, from and to`);
    Object.entries({ amount, wind, seed, from }).forEach(([name, v]) => finite('ambient', name, v));
    if (amount < 0 || amount > 1) fail('ambient', `amount is ${amount}, it goes from 0 to 1`);
    if (wind < -1 || wind > 1) fail('ambient', `wind is ${wind}, it goes from -1 (left) to 1 (right)`);
    if (to !== Infinity) finite('ambient', 'to', to);
    if (from >= to) fail('ambient', `from is ${from} and to is ${to}: it ends after it starts`);
    const list = all('ambient', sel);
    const contexts = list.map((e) => {
      if (!(e instanceof HTMLCanvasElement)) fail('ambient', `${tag(e)} is not a <canvas>: lay one over the scene`);
      // Always painted by the processor: with the graphics card, reading it back would change its pixels.
      const g = e.getContext('2d', { willReadFrequently: true });
      if (!g) fail('ambient', `${tag(e)} is already used with another kind of context: give ambient its own <canvas>`);
      return g;
    });
    const boxes = bare(list, () => list.map((e) => {
      if (!laidOut(e)) return null;
      if (!sized.has(e)) {
        // A box that follows the pixels of the canvas would change with each size written to it: two shapes, one box.
        const [one, other] = [1, 3].map((w) => { Object.assign(e, { width: w, height: 1 }); return sizes('ambient', e); });
        if (one.W !== other.W || one.H !== other.H) fail('ambient', `the size of ${tag(e)} comes from its own pixels: give it both width and height in CSS (inset does not stretch a canvas)`);
        sized.add(e);
      }
      return sizes('ambient', e);
    }));
    // At 0 there is no scene before it to come from.
    const k = t < from || t >= to ? 0 : Math.min(from <= 0 ? 1 : smooth((t - from) / 0.5), smooth((to - t) / 0.5));
    const bits = [...new Uint32Array(new Float64Array([seed + 0]).buffer)];
    list.forEach((e, i) => {
      const g = contexts[i];
      g.save();
      try {
        const rgb = rgba(color, g);
        const alpha = rgb.pop();
        const [W, H] = boxes[i] ? [Math.round(boxes[i].w), Math.round(boxes[i].h)] : [0, 0];
        if (!W || !H) return;
        if (e.width !== W || e.height !== H) Object.assign(e, { width: W, height: H });
        // Whatever the scene left set in the context does not count.
        Object.assign(g, { globalAlpha: 1, globalCompositeOperation: 'source-over', filter: 'none', shadowColor: 'transparent', imageSmoothingEnabled: true, imageSmoothingQuality: 'low' });
        g.setTransform(1, 0, 0, 1, 0, 0);
        g.clearRect(0, 0, W, H);
        if (k * alpha * amount) kinds[kind].draw(g, { t, a: W / H, W, H, amount, wind, rgb, k: k * alpha, seed: [...bits, Object.keys(kinds).indexOf(kind)] });
      } finally { g.restore(); }
    });
  };

  // The recorded footage of video/clips.json, a frame at a time: `img` shows the one of second t of the clip `name`, which
  // starts at `from`. Before it, and after its end without `hold`, the image is hidden, with its first or last frame in
  // place so that its box does not change. It writes `src` and `visibility`. Call it before layers, which measures the image.
  const clip = (t, img, name, from, opts = {}) => {
    finite('clip', 't', t);
    const { clips, fps, jumps } = window.gwEngine;
    if (!clips) fail('clip', 'there is no video/clips.json, where the footage is listed');
    if (!Object.hasOwn(clips, name)) fail('clip', `${typeof name === 'string' ? `"${name}"` : String(name)} is not a clip of clips.json; there are ${Object.keys(clips).join(', ') || 'none'}`);
    finite('clip', 'from', from);
    if (typeof opts !== 'object' || !opts) fail('clip', `the options are ${opts}, not { hold }`);
    const { hold = false, ...rest } = opts;
    const [unknown] = Object.keys(rest);
    if (unknown) fail('clip', `there is no option "${unknown}": there is only hold`);
    if (typeof hold !== 'boolean') fail('clip', `hold is ${hold}, it is true or false`);
    const list = all('clip', img);
    for (const e of list) if (!(e instanceof HTMLImageElement)) fail('clip', `${tag(e)} is not an <img>: the frames are shown in one`);
    const { base, frames, cuts } = clips[name];
    // Room for a `from` rounded to the millisecond, half of which is 0.015 of a frame.
    const SLACK = 0.02;
    const n = Math.floor((t - from) * fps + SLACK);
    const shown = n >= 0 && (n < frames || hold);
    const src = `${base}${String(clamp(n, 0, frames - 1)).padStart(5, '0')}.jpg`;
    for (const e of list) {
      if (e.getAttribute('src') !== src) e.src = src;
      if (shown) clear(e, 'visibility'); else e.style.visibility = 'hidden';
    }
    // For the engine: in which frame of the video each jump falls.
    for (const cut of cuts) {
      const at = Math.ceil(cut + from * fps - SLACK - 1e-9);
      jumps.set(`${name} ${cut} ${at}`, [name, cut, at]);
    }
  };

  Object.assign(window.kit, { layers, push, light, ambient, clip });
})();
