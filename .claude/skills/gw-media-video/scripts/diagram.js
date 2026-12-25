// Injected by video.mjs after kit.js: diagrams and charts in window.kit. Pure functions of t, like the rest.
(() => {
  const { clamp, out, inOut } = window.kit;
  const linear = (x) => x;
  const fail = (fn, why) => { throw new Error(`${fn}: ${why}`); };
  const finite = (fn, name, v) => { if (!Number.isFinite(v)) fail(fn, `${name} is ${v}, not a finite number`); };
  const all = (fn, sel) => {
    const list = typeof sel === 'string' ? [...document.querySelectorAll(sel)]
      : sel instanceof Element ? [sel] : [...(sel || [])];
    if (!list.length) fail(fn, `${typeof sel === 'string' ? `"${sel}"` : 'the element list'} finds nothing`);
    return list;
  };
  const one = (fn, sel) => {
    const list = all(fn, sel);
    if (list.length > 1) fail(fn, `"${sel}" finds ${list.length} elements, it must be one`);
    return list[0];
  };
  const tagged = (fn, list, tags) => {
    for (const e of list) if (!(e instanceof SVGElement) || !tags.includes(e.localName)) fail(fn, `<${e.localName}> is not an SVG ${tags.join(', ')}`);
    return list;
  };
  // Own clock instead of kit.p: a dur of 0 is a cut at `from`, not 0 / 0.
  const progress = (fn, t, from, dur, ease) => {
    finite(fn, 't', t);
    finite(fn, 'from', from);
    finite(fn, 'dur', dur);
    if (dur < 0) fail(fn, `dur is ${dur}, it cannot be negative`);
    if (t < from) return 0;
    return clamp(ease(dur ? clamp((t - from) / dur) : 1));
  };
  const laidOut = (e) => e.getClientRects().length > 0;
  // The path's matrix to the screen, or null when it is not rendered or is scaled to nothing.
  const matrix = (path) => {
    const m = laidOut(path.ownerSVGElement) && path.getScreenCTM();
    return m && Math.abs(m.a * m.d - m.b * m.c) > 1e-9 ? m : null;
  };

  const each = (t, sel, from, step, fn) => {
    finite('each', 'from', from);
    finite('each', 'step', step);
    all('each', sel).forEach((e, i) => fn(t, e, from + i * step, i));
  };

  const SHAPES = ['path', 'line', 'polyline', 'polygon', 'circle', 'ellipse', 'rect'];
  const traceable = (fn, e) => {
    // With it the dash is measured on screen, not along pathLength: under a scaled viewBox it traces at another pace.
    if (getComputedStyle(e).vectorEffect === 'non-scaling-stroke') fail(fn, 'the element has vector-effect="non-scaling-stroke", which the tracing cannot follow');
    // The mark says the inline dash is ours: cleared first, so only the element's own one is left to read.
    if (e.hasAttribute('data-kit-draw')) e.style.strokeDasharray = '';
    if (getComputedStyle(e).strokeDasharray !== 'none') fail(fn, 'the element has its own stroke-dasharray, which the tracing needs');
    e.setAttribute('data-kit-draw', '');
  };
  const trace = (e, k) => {
    e.setAttribute('pathLength', '1');
    // Hidden at 0: a round cap would leave a dot. No dash at 1: it would leave a seam.
    e.style.visibility = k > 0 ? '' : 'hidden';
    e.style.strokeDasharray = k < 1 ? '1 2' : '';
    e.style.strokeDashoffset = k < 1 ? String(1 - k) : '';
  };
  const draw = (t, sel, from, dur, { ease = inOut } = {}) => {
    const k = progress('draw', t, from, dur, ease);
    for (const e of tagged('draw', all('draw', sel), SHAPES)) {
      traceable('draw', e);
      trace(e, k);
    }
  };

  const SIDES = { left: [0, 0.5, -1, 0], right: [1, 0.5, 1, 0], top: [0.5, 0, 0, -1], bottom: [0.5, 1, 0, 1] };
  const link = (t, sel, a, b, from, dur, { bend = 0, gap = 8, sides, ease = inOut } = {}) => {
    const k = progress('link', t, from, dur, ease);
    finite('link', 'bend', bend);
    finite('link', 'gap', gap);
    if (sides && (sides.length !== 2 || !sides.every((s) => Object.hasOwn(SIDES, s)))) {
      fail('link', `sides "${sides}" are not two of left, right, top, bottom`);
    }
    const ends = [one('link', a), one('link', b)];
    for (const path of tagged('link', all('link', sel), ['path'])) {
      traceable('link', path);
      const m = k > 0 && ends.every(laidOut) && matrix(path);
      // No line, no d: a stale one from another frame would make this one depend on the order.
      if (!m) { path.setAttribute('d', ''); trace(path, 0); continue; }
      const inverse = m.inverse();
      const [A, B] = ends.map((e) => {
        const r = e.getBoundingClientRect();
        const c = [[r.left, r.top], [r.right, r.top], [r.left, r.bottom], [r.right, r.bottom]]
          .map(([x, y]) => new DOMPoint(x, y).matrixTransform(inverse));
        const xs = c.map((q) => q.x);
        const ys = c.map((q) => q.y);
        return { l: Math.min(...xs), r: Math.max(...xs), t: Math.min(...ys), b: Math.max(...ys) };
      });
      let pair = sides;
      if (!pair) {
        const gx = Math.max(B.l - A.r, A.l - B.r);
        const gy = Math.max(B.t - A.b, A.t - B.b);
        if (gx < 0 && gy < 0) fail('link', 'the two elements overlap, so no sides face each other (give sides)');
        if (gx >= gy) pair = B.l + B.r > A.l + A.r ? ['right', 'left'] : ['left', 'right'];
        else pair = B.t + B.b > A.t + A.b ? ['bottom', 'top'] : ['top', 'bottom'];
      }
      const [s1, s2] = pair.map((s) => SIDES[s]);
      // Facing sides closer than both gaps would draw the line backwards. Sides chosen to look away are left alone.
      if (s1[2] === -s2[2] && s1[3] === -s2[3]) {
        const apart = s1[2] > 0 ? B.l - A.r : s1[2] < 0 ? A.l - B.r : s1[3] > 0 ? B.t - A.b : A.t - B.b;
        if (apart >= 0 && apart < 2 * gap - 1e-6) {
          fail('link', `a and b are ${+apart.toFixed(2)} apart, less than twice the gap (${gap}): the line would point backwards`);
        }
      }
      const [[x1, y1], [x2, y2]] = [A, B].map((box, i) => {
        const [u, v, dx, dy] = SIDES[pair[i]];
        return [box.l + (box.r - box.l) * u + dx * gap, box.t + (box.b - box.t) * v + dy * gap];
      });
      const length = Math.hypot(x2 - x1, y2 - y1);
      // The control point sits twice as far as the curve gets: `bend` is where the middle of the line passes.
      const curve = bend && length
        ? `Q ${(x1 + x2) / 2 + (2 * bend * (y2 - y1)) / length} ${(y1 + y2) / 2 - (2 * bend * (x2 - x1)) / length}` : 'L';
      path.setAttribute('d', `M ${x1} ${y1} ${curve} ${x2} ${y2}`);
      trace(path, k);
    }
  };

  const along = (t, sel, path, from, dur, { turn = false, ease = inOut } = {}) => {
    const k = progress('along', t, from, dur, ease);
    const elements = all('along', sel);
    const line = tagged('along', [one('along', path)], SHAPES)[0];
    for (const e of elements) {
      const svg = e instanceof SVGElement && e.ownerSVGElement;
      e.style.transform = 'none';
      e.style.visibility = 'hidden';
      // A link that has not started yet has an empty d, which has no points to ask for.
      const empty = line.localName === 'path' && !(line.getAttribute('d') || '').trim();
      const m = t >= from && t < from + dur && !empty && laidOut(e) && matrix(line);
      if (!m) continue;
      if (!svg && getComputedStyle(e).display === 'inline') fail('along', `<${e.localName}> is inline and cannot be moved`);
      const center = (transform) => {
        e.style.transform = transform;
        const r = e.getBoundingClientRect();
        return [r.x + r.width / 2, r.y + r.height / 2];
      };
      // Where the element is and where 100 px of its own translate take it on screen: valid under any ancestor transform.
      const c = center('none');
      const [ax, ay] = center('translate(100px, 0px)').map((v, i) => (v - c[i]) / 100);
      const [bx, by] = center('translate(0px, 100px)').map((v, i) => (v - c[i]) / 100);
      const det = ax * by - ay * bx;
      if (Math.abs(det) < 1e-9) { e.style.transform = 'none'; continue; }
      const local = (x, y) => [(x * by - y * bx) / det, (y * ax - x * ay) / det];
      const length = line.getTotalLength();
      const at = (s) => line.getPointAtLength(clamp(s, 0, length)).matrixTransform(m);
      const q = at(k * length);
      const [dx, dy] = local(q.x - c[0], q.y - c[1]);
      let angle = 0;
      if (turn) {
        const before = at(k * length - 0.5);
        const after = at(k * length + 0.5);
        const [vx, vy] = local(after.x - before.x, after.y - before.y);
        angle = (Math.atan2(vy, vx) * 180) / Math.PI;
      }
      if (svg) e.style.transformBox = 'fill-box';
      e.style.transformOrigin = '50% 50%';
      e.style.transform = `translate(${dx}px, ${dy}px) rotate(${angle}deg)`;
      e.style.visibility = '';
    }
  };

  const plot = ({ box, x, y, cut = false } = {}) => {
    if (!Array.isArray(box) || box.length !== 4) fail('plot', 'box must be [x, y, width, height]');
    box.forEach((v) => finite('plot', 'box', v));
    const [left, top, width, height] = box;
    if (width <= 0 || height <= 0) fail('plot', `box is ${width} by ${height}, it is empty`);
    for (const [name, range] of [['x', x], ['y', y]]) {
      if (!Array.isArray(range) || range.length !== 2) fail('plot', `${name} must be [min, max]`);
      range.forEach((v) => finite('plot', name, v));
      if (range[0] >= range[1]) fail('plot', `${name} range [${range}] is reversed or empty`);
    }
    const inside = (fn, name, v, [min, max]) => {
      finite(fn, name, v);
      if (v < min || v > max) fail(fn, `${name} = ${v} is outside [${min}, ${max}]: nothing leaves the frame`);
      return v;
    };
    const px = (v) => left + ((v - x[0]) / (x[1] - x[0])) * width;
    const py = (v) => top + height - ((v - y[0]) / (y[1] - y[0])) * height;

    // Checked points; a gap is null, written as null or as [x, null].
    const read = (fn, points) => {
      if (!Array.isArray(points)) fail(fn, 'points must be a list of [x, y]');
      let last = -Infinity;
      const list = points.map((q) => {
        if (q === null) return null;
        if (!Array.isArray(q) || q.length !== 2) fail(fn, `point ${q} is not [x, y] or null`);
        inside(fn, 'x', q[0], x);
        if (q[0] <= last) fail(fn, `x does not increase: ${q[0]} after ${last}`);
        last = q[0];
        if (q[1] === null) return null;
        inside(fn, 'y', q[1], y);
        return q;
      });
      if (!list.some(Boolean)) fail(fn, 'there is no measured point');
      return list;
    };
    // Writes the line up to `end` on the x axis. A lone point is a zero-length stroke, which only a round cap paints.
    const write = (paths, points, end) => {
      let d = '';
      // From all the points, not the ones shown so far: the cap must not depend on which frames were asked before.
      const lone = points.some((q, i) => q && !points[i - 1] && !points[i + 1]);
      points.forEach((q, i) => {
        if (!q) return;
        const prev = points[i - 1];
        if (prev && end > prev[0]) {
          const u = Math.min(1, (end - prev[0]) / (q[0] - prev[0]));
          d += ` L ${px(prev[0] + (q[0] - prev[0]) * u)} ${py(prev[1] + (q[1] - prev[1]) * u)}`;
        } else if (!prev && end >= q[0]) {
          d += ` M ${px(q[0])} ${py(q[1])}`;
          if (!points[i + 1]) d += ' h 0';
        }
      });
      for (const path of paths) {
        path.setAttribute('d', d.trim());
        // data-kit-cap keeps the path's own inline cap while ours is on.
        if (lone) {
          if (!path.hasAttribute('data-kit-cap')) path.setAttribute('data-kit-cap', path.style.strokeLinecap);
          path.style.strokeLinecap = 'round';
        } else if (path.hasAttribute('data-kit-cap')) {
          path.style.strokeLinecap = path.getAttribute('data-kit-cap');
          path.removeAttribute('data-kit-cap');
        }
      }
    };

    const line = (t, sel, points, from, dur, { ease = linear } = {}) => {
      const k = progress('plot.line', t, from, dur, ease);
      const list = read('plot.line', points);
      // The whole x range takes `dur`, so lines with different gaps or ends stay on the same clock.
      // x[1] itself at the end: the sum can fall short of it, and a last lone point would never show.
      const end = k <= 0 ? -Infinity : k < 1 ? x[0] + (x[1] - x[0]) * k : x[1];
      write(tagged('plot.line', all('plot.line', sel), ['path']), list, end);
    };
    const morph = (t, sel, before, after, from, dur, { ease = inOut } = {}) => {
      const k = progress('plot.morph', t, from, dur, ease);
      const a = read('plot.morph', before);
      const b = read('plot.morph', after);
      if (a.length !== b.length) fail('plot.morph', `before has ${a.length} points and after has ${b.length}`);
      const mixed = a.map((q, i) => {
        if (!q !== !b[i]) fail('plot.morph', `the gaps differ at point ${i}`);
        if (!q) return null;
        if (q[0] !== b[i][0]) fail('plot.morph', `x differs at point ${i}: ${q[0]} and ${b[i][0]}`);
        return [q[0], q[1] + (b[i][1] - q[1]) * k];
      });
      write(tagged('plot.morph', all('plot.morph', sel), ['path']), mixed, Infinity);
    };
    const bars = (t, sel, values, from, dur, { step = 0, ease = out } = {}) => {
      progress('plot.bars', t, from, dur, ease);
      finite('plot.bars', 'step', step);
      if (!cut && (y[0] > 0 || y[1] < 0)) fail('plot.bars', `zero is not in y [${y}]: bars start at zero (cut: true, and say so on screen)`);
      if (!Array.isArray(values)) fail('plot.bars', 'values must be a list');
      values.forEach((v) => inside('plot.bars', 'value', v, y));
      const rects = tagged('plot.bars', all('plot.bars', sel), ['rect']);
      if (rects.length !== values.length) fail('plot.bars', `${rects.length} rect for ${values.length} values`);
      const base = clamp(0, y[0], y[1]);
      rects.forEach((r, i) => {
        const end = py(base + (values[i] - base) * progress('plot.bars', t, from + i * step, dur, ease));
        r.setAttribute('y', Math.min(end, py(base)));
        r.setAttribute('height', Math.abs(py(base) - end));
      });
    };
    return {
      X: (v) => px(inside('plot.X', 'x', v, x)),
      Y: (v) => py(inside('plot.Y', 'y', v, y)),
      line, morph, bars,
    };
  };

  const num = (lang, decimals) => {
    let known = [];
    try { known = Intl.NumberFormat.supportedLocalesOf(lang); } catch { /* not a language tag */ }
    if (!known.length) fail('num', `"${lang}" is not a language such as es or en`);
    if (!Number.isInteger(decimals) || decimals < 0 || decimals > 20) fail('num', `decimals is ${decimals}, not a whole number from 0 to 20`);
    const format = new Intl.NumberFormat(lang, { minimumFractionDigits: decimals, maximumFractionDigits: decimals, signDisplay: 'negative' });
    return (n) => { finite('num', 'the value', n); return format.format(n); };
  };

  Object.assign(window.kit, { each, draw, link, along, plot, num });
})();
