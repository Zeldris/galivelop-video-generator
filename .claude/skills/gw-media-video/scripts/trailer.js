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
  // natural pixel on each axis. The engine decodes the images of the page before the first frame, so one with no size
  // yet got its file in this frame: it is judged when it loads, with the size it takes then, and an error there fails
  // the engine all the same.
  const picture = (img, use) => {
    let box = sizes('layers', img);
    const { objectFit, objectPosition } = getComputedStyle(img);
    const { src } = img;
    const judge = () => {
      const { x, y, w, h } = box;
      const [nw, nh] = [img.naturalWidth, img.naturalHeight];
      if (!nw || !nh || img.src !== src) return;
      const [contain, cover] = [Math.min(w / nw, h / nh), Math.max(w / nw, h / nh)];
      const k = { contain, cover, none: 1, 'scale-down': Math.min(1, contain) }[objectFit];
      const [kx, ky] = k === undefined ? [w / nw, h / nh] : [k, k];
      const [ax, ay] = objectPosition.match(/calc\(.*?\)|\S+/g).map((v, i) => length(v, i ? h - nh * ky : w - nw * kx));
      finite('layers', `object-position of ${tag(img)}, "${objectPosition}",`, ax + ay);
      const [x0, y0] = [Math.max(0, ax), Math.max(0, ay)];
      use([x + x0, y + y0, Math.min(w, ax + nw * kx) - x0, Math.min(h, ay + nh * ky) - y0], [kx, ky]);
    };
    if (img.complete) judge();
    else img.addEventListener('load', () => { if (laidOut(img)) box = sizes('layers', img); judge(); }, { once: true });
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

  Object.assign(window.kit, { layers, push });
})();
