#!/usr/bin/env node
// Renders the video of a piece: <piece>/video/index.html (picture) + <piece>/video/music.wav (music) + <piece>/video/voice.wav
// (optional narration, from second 0), or .flac, .mp3, .ogg. The sound follows <piece>/video/sound.json: see sound.mjs.
// A narration needs video/voices.json, the list of its recordings: check and render fail if one is split (voices.mjs).
//
//   node video.mjs check  <piece>              reading time, frame limits and overlaps of every [data-read] text;
//                                             a warning for a screen of text that stays too little or too long;
//                                             nothing painted over an <img> without data-over; music and voice;
//                                             the sound of media/video.mp4, if there is one
//   node video.mjs stills <piece> 1.2,4,9.5    <piece>/video/work/stills.jpg, a contact sheet of those seconds
//   node video.mjs render <piece>              check, then media/video.mp4 and media/poster.jpg; how long it took
//                                             is added to video/renders.jsonl, also when it fails
//   node video.mjs brief  <piece>              the request for the music, in Markdown
//   node video.mjs mix    <piece>              new sound for media/video.mp4; its image is copied, not drawn again
//
// Recorded footage is listed in <piece>/video/clips.json and checked in every mode: see clips.mjs.
// The page sets window.video = { duration, poster, seek(t) }; seek draws the frame of second t and nothing else moves.
// If an <img> changes file in seek, the engine waits for it and calls seek(t) again.
// Size: <meta name="gw-size" content="1920x1080">. Network is blocked; fonts and images are local files.
// Playwright is resolved from GW_PLAYWRIGHT_DIR if set, then from the current folder. Also needs ffmpeg and ffprobe.
import { spawn } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { readClips } from './clips.mjs';
import { master, mount, prepare, probe, request, verify } from './sound.mjs';
import { voiceIssues } from './voices.mjs';

const FPS = 30;
const WORKERS = Number(process.env.GW_VIDEO_WORKERS) || 3;
const HERE = dirname(fileURLToPath(import.meta.url));
const die = (m) => { console.error(`video.mjs: ${m}`); process.exit(1); };
// Once the browser is open, errors are thrown: the last lines of this file close everything before leaving.
const fail = (m) => { throw new Error(m); };

const [, , mode, folder, times] = process.argv;
if (!['check', 'stills', 'render', 'brief', 'mix'].includes(mode) || !folder) die('usage: node video.mjs check|stills|render|brief|mix <piece> [seconds,...]');
const piece = resolve(folder);
const source = join(piece, 'video', 'index.html');
const work = join(piece, 'video', 'work');
if (!existsSync(source)) die(`${source} does not exist`);
const size = /name="gw-size"\s+content="(\d+)x(\d+)"/.exec(readFileSync(source, 'utf8'));
if (!size) die('index.html lacks <meta name="gw-size" content="1920x1080">');
const [width, height] = [Number(size[1]), Number(size[2])];

function playwright() {
  for (const d of [process.env.GW_PLAYWRIGHT_DIR, process.cwd()].filter(Boolean)) {
    try { return createRequire(join(resolve(d), 'x.js'))('playwright'); } catch { /* next */ }
  }
  return die('Playwright not found; set GW_PLAYWRIGHT_DIR to a folder that has it');
}

let browser;
let ffmpeg;
let clips = null; // what kit.clip shows, from clips.mjs
const pages = [];
const problems = new Set();
const pending = new Set();

// Runs in the page before its scripts, and leaves there window.gwEngine: `seek`, which every mode uses instead of
// window.video.seek, and the clips, for kit.clip and for the checks.
function engine({ clips, fps }) {
  const TRIES = 10;
  const PATIENCE = 30000; // ms
  const names = Object.keys(clips ?? {});
  for (const name of names) clips[name].base = new URL(clips[name].base).href;
  const ready = new WeakMap(); // <img> -> the file it had when it was last waited for
  const dead = new Set(); // files that cannot be shown: asked for again in each call, they would never be ready
  const file = (i) => `${i.getAttribute('src') ?? ''} ${i.getAttribute('srcset') ?? ''}`;
  const filled = (i) => file(i) !== ' ' || i.currentSrc;
  const short = (i) => (i.currentSrc || i.src).slice(0, 200);
  const decode = (images) => Promise.all(images.map((i) => {
    i.loading = 'eager'; // a lazy one that is not laid out would never arrive
    i.decoding = 'sync'; // drawn in the same frame, never a moment later
    ready.set(i, file(i));
    return i.decode();
  }));
  // Rule 1 for footage: a data-fill layer that kit.clip hides, before or after its frames, leaves the frame open unless
  // another one of its world is in view. Looked at when the second is drawn, whatever the order of clip, layers and scenes.
  const gap = (t) => {
    for (const e of document.querySelectorAll('img[data-fill]')) {
      const clip = e.style.visibility === 'hidden' && own.clipOf(e.src);
      const world = e.parentElement;
      if (!clip || !world.checkVisibility({ visibilityProperty: true }) || !e.checkVisibility({ opacityProperty: true })) continue;
      if ([...world.children].some((o) => o !== e && o.hasAttribute('data-fill') && o.checkVisibility({ visibilityProperty: true, opacityProperty: true }))) continue;
      throw new Error(`layers: the data-fill layer <img${e.id && `#${e.id}`}> shows nothing at second ${+t.toFixed(3)}, when clip "${clip.name}" has not started or is over: start it with the scene, and cut before it ends or use hold: true`);
    }
  };
  const own = {
    clips, fps, broken: new Set(),
    // Which clip a file is, and which of its parts, counted between jumps; or null.
    clipOf(src) {
      const name = names.find((n) => src.startsWith(clips[n].base));
      if (name === undefined) return null;
      const frame = parseInt(src.slice(clips[name].base.length), 10);
      return { name, part: clips[name].cuts.filter((c) => c <= frame).length };
    },
    async open() {
      await decode([...document.images].filter(filled));
      await own.seek(0);
    },
    async seek(t) {
      for (let n = 1; ; n++) {
        // With a file on its way, a rule may fail for the size it does not have yet: only the last call counts.
        let failed = null;
        try { window.video.seek(t); } catch (e) { failed = [e]; }
        const late = [...document.images].filter((i) => filled(i) && !dead.has(file(i)) && (!i.complete || ready.get(i) !== file(i)));
        // One that is already complete was perhaps changed after something measured it: once more, and only once.
        const again = late.length && (n === 1 || late.some((i) => !i.complete));
        if (again && n === TRIES) throw new Error(`the images of second ${t} are not ready after ${TRIES} calls to seek, which must ask for the same files each time: ${late.map(short).join(', ')}`);
        if (late.length) {
          let timer;
          const slow = new Promise((_, no) => { timer = setTimeout(() => no(new Error(`the images of second ${t} do not arrive: ${late.filter((i) => !i.complete).map(short).join(', ')}`)), PATIENCE); });
          const arrive = Promise.all(late.map((i) => {
            const asked = file(i);
            return decode([i]).catch(() => {
              if (!i.isConnected || file(i) !== asked) return;
              dead.add(asked);
              own.broken.add(`not loaded: ${short(i)}`);
            });
          }));
          try { await Promise.race([arrive, slow]); } finally { clearTimeout(timer); }
        }
        if (again) continue;
        if (failed) throw failed[0];
        gap(t);
        return;
      }
    },
  };
  window.gwEngine = own;
}

async function open() {
  const page = await browser.newPage({ viewport: { width, height } });
  page.on('pageerror', (e) => problems.add(e.message));
  page.on('request', (r) => pending.add(r));
  page.on('requestfinished', (r) => pending.delete(r));
  page.on('requestfailed', (r) => {
    pending.delete(r);
    // Aborted: the scene removed the element before its file arrived. Blocked network requests say ERR_FAILED.
    if (r.failure()?.errorText !== 'net::ERR_ABORTED') problems.add(`not loaded: ${r.url()}`);
  });
  await page.route(/^(https?|wss?):/, (r) => r.abort());
  await page.addInitScript(engine, { clips, fps: FPS });
  for (const script of ['kit.js', 'diagram.js', 'trailer.js']) await page.addInitScript({ path: join(HERE, script) });
  await page.goto(pathToFileURL(source).href);
  await page.evaluate(async () => {
    await Promise.all([...document.fonts].map((f) => f.load()));
    await window.gwEngine.open();
  }).catch((e) => problems.add(e.message));
  if (problems.size) fail([...problems].join('\n'));
  pages.push(page);
  return page;
}

// Files that a scene asks for after the page opened fail later: called again once every frame is drawn.
async function settled() {
  const wait = (ms) => new Promise((r) => { setTimeout(r, ms); });
  for (const page of pages) {
    const broken = await Promise.race([wait(5000), page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
      await new Promise((r) => { requestAnimationFrame(() => requestAnimationFrame(r)); });
      return [...window.gwEngine.broken];
    })]);
    for (const b of broken ?? []) problems.add(b);
  }
  for (let i = 0; pending.size && i < 50; i++) await wait(100);
  if (problems.size) fail([...problems].join('\n'));
}

// What can be seen at a point of the frame, for check and covers: leaves window.gwEngine.sight in the page.
// The points are looked up with elementsFromPoint, so everything must take the pointer meanwhile (`hittable`).
async function sight(page) {
  // A file:// image taints the canvas; the same bytes as a data: URL do not.
  const types = { png: 'png', jpg: 'jpeg', jpeg: 'jpeg', webp: 'webp', gif: 'gif', avif: 'avif', svg: 'svg+xml' };
  await page.exposeFunction('gwImage', (src) => {
    if (!src.startsWith('file:')) return src;
    const file = fileURLToPath(src.split(/[?#]/)[0]);
    return `data:image/${types[file.split('.').pop().toLowerCase()] ?? 'png'};base64,${readFileSync(file).toString('base64')}`;
  });
  await page.evaluate(({ width, height }) => {
    const FAINT = 0.05;
    const css = (e, pseudo) => getComputedStyle(e, pseudo);
    const opacity = (e) => { let o = 1; for (let n = e; n; n = n.parentElement) o *= Number(css(n).opacity); return o; };
    const alpha = (c) => {
      if (c === 'none' || c === 'transparent') return 0;
      const m = /^rgba\(.*,\s*([\d.]+)\)$|\/\s*([\d.]+)\)$/.exec(c);
      return m ? Number(m[1] ?? m[2]) : 1;
    };
    // Alpha of each image file; null (not readable) counts as opaque.
    const files = new Map();
    const read = async (src) => {
      try {
        const i = new Image();
        i.src = await window.gwImage(src);
        await i.decode();
        const k = Math.min(1, 1024 / Math.max(i.naturalWidth, i.naturalHeight));
        const c = document.createElement('canvas');
        [c.width, c.height] = [i.naturalWidth, i.naturalHeight].map((n) => Math.max(1, Math.round(n * k)));
        const g = c.getContext('2d', { willReadFrequently: true });
        g.drawImage(i, 0, 0, c.width, c.height);
        return { w: c.width, h: c.height, data: g.getImageData(0, 0, c.width, c.height).data };
      } catch { return null; }
    };
    // The frames of a clip are opaque, and there are hundreds: they are not read, only where the picture falls in its box.
    const { clipOf } = window.gwEngine;
    const SOLID = { w: 1, h: 1, data: [0, 0, 0, 255] };
    // Screen <-> local matrix of an HTML box: offsetX/Y of an event undo every transform. Far points hide their rounding.
    const matrix = (e) => {
      const at = (clientX, clientY) => {
        const v = new MouseEvent('gw-probe', { clientX, clientY });
        e.dispatchEvent(v);
        return [v.offsetX, v.offsetY];
      };
      const F = 1e5;
      const [o, x, y, z] = [at(0, 0), at(F, 0), at(0, F), at(-F, -F)];
      const [a, b, c, d] = [(x[0] - o[0]) / F, (x[1] - o[1]) / F, (y[0] - o[0]) / F, (y[1] - o[1]) / F];
      return new DOMMatrix([a, b, c, d, (x[0] + y[0] + z[0]) / 3, (x[1] + y[1] + z[1]) / 3]);
    };
    const move = (m, x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f];
    // Alpha (0 to 1) of the image at a point of the screen, following object-fit and object-position.
    const pixel = (i, x, y) => {
      if (!i.file) return 1;
      const [px, py] = move(i.local, x, y);
      const s = i.style;
      const n = (k) => parseFloat(s[k]) || 0;
      const [w, h] = [i.e.clientWidth - n('paddingLeft') - n('paddingRight'), i.e.clientHeight - n('paddingTop') - n('paddingBottom')];
      let [dw, dh] = [w, h];
      if (s.objectFit !== 'fill' && i.e.naturalWidth) {
        const [kx, ky] = [w / i.e.naturalWidth, h / i.e.naturalHeight];
        const k = { cover: Math.max(kx, ky), contain: Math.min(kx, ky), none: 1 }[s.objectFit] ?? Math.min(1, kx, ky);
        [dw, dh] = [i.e.naturalWidth * k, i.e.naturalHeight * k];
      }
      const [ox, oy] = s.objectPosition.split(' ').map((v, k) => (v.endsWith('%') ? ([w - dw, h - dh][k] * parseFloat(v)) / 100 : parseFloat(v) || 0));
      const [u, v] = [(px - n('paddingLeft') - ox) / dw, (py - n('paddingTop') - oy) / dh];
      if (u < 0 || v < 0 || u >= 1 || v >= 1) return 0;
      return i.file.data[(Math.floor(v * i.file.h) * i.file.w + Math.floor(u * i.file.w)) * 4 + 3] / 255;
    };
    const steps = (a, b, gap, most) => {
      const n = Math.max(2, Math.min(most, Math.ceil((b - a) / gap)));
      return Array.from({ length: n + 1 }, (_, i) => a + (b - a) * Math.min(0.99, Math.max(0.01, i / n)));
    };
    const grid = (r) => {
      const xs = steps(Math.max(0, r.left), Math.min(width, r.right), 12, 40);
      return steps(Math.max(0, r.top), Math.min(height, r.bottom), 12, 40).flatMap((y) => xs.map((x) => [x, y]));
    };
    const meet = (a, b) => ({ left: Math.max(a.left, b.left), top: Math.max(a.top, b.top), right: Math.min(a.right, b.right), bottom: Math.min(a.bottom, b.bottom) });
    const some = (r) => r.right > r.left && r.bottom > r.top;
    const ink = (e, s) => (e instanceof SVGElement ? Math.max(alpha(s.fill) * Number(s.fillOpacity), alpha(s.stroke) * Number(s.strokeOpacity))
      : Math.max(alpha(s.webkitTextFillColor), parseFloat(s.webkitTextStrokeWidth) > 0 ? alpha(s.webkitTextStrokeColor) : 0));
    // The images on screen at this moment, and whether an element is opaque at a point.
    const look = async () => {
      const images = [];
      for (const e of document.querySelectorAll('img')) {
        const box = meet(e.getBoundingClientRect(), { left: 0, top: 0, right: width, bottom: height });
        const style = css(e);
        if (!some(box) || style.visibility === 'hidden' || opacity(e) <= FAINT) continue;
        const src = e.currentSrc || e.src;
        const clip = clipOf(e.src);
        if (!clip && !files.has(src)) files.set(src, await read(src));
        images.push({ e, box, style, file: clip ? SOLID : files.get(src), local: matrix(e), solid: opacity(e) > 0.99 });
      }
      const shown = new Map(images.map((i) => [i.e, i]));
      const opaque = new Map();
      const solid = (e, x, y) => {
        if (shown.has(e)) return shown.get(e).solid && pixel(shown.get(e), x, y) > 0.99;
        if (!opaque.has(e)) opaque.set(e, !(e instanceof SVGElement) && alpha(css(e).backgroundColor) === 1 && opacity(e) > 0.99);
        return opaque.get(e);
      };
      // Whether some of an <img> is seen: neither clipped away nor all under something opaque.
      const sees = (e) => shown.has(e) && grid(shown.get(e).box).some(([x, y]) => {
        const stack = document.elementsFromPoint(x, y);
        const at = stack.indexOf(e);
        return at >= 0 && pixel(shown.get(e), x, y) >= 0.2 && !stack.slice(0, at).some((n) => solid(n, x, y));
      });
      return { images, solid, sees };
    };
    window.gwEngine.sight = { FAINT, css, opacity, alpha, ink, matrix, move, pixel, steps, grid, meet, some, look };
  }, { width, height });
}

async function check(page, total, voiced) {
  await sight(page);
  return page.evaluate(async ({ width, height, total, voiced }) => {
    const STEP = 0.1;
    const all = [...document.querySelectorAll('[data-read]')];
    const seen = new Map(all.map((e) => [e, { best: 0, run: 0, rect: '', text: '' }]));
    const issues = new Set();
    const { clips, fps, clipOf, seek, sight: { FAINT, css, opacity, ink, look } } = window.gwEngine;
    const notices = [...document.querySelectorAll('[data-trimmed]')];
    const written = new Set(); // the notices that have text at some moment
    const name = (e) => `"${e.textContent.trim().replace(/\s+/g, ' ').slice(0, 60)}"`;
    // Whether no clip-path or overflow, of the element or around it, hides its text. The hit test follows the real clipped
    // shape, so a bevel that leaves the letters whole does not count. It does not see an element drawn on top, unless it is given
    // `solid`: then some of the text must be really on screen, and nothing opaque over it.
    const uncovered = (e, box, solid) => {
      let looked = !solid;
      const texts = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
      const range = document.createRange();
      while (texts.nextNode()) {
        if (!texts.currentNode.data.trim()) continue;
        const own = texts.currentNode.parentElement;
        if (solid && (css(own).visibility === 'hidden' || opacity(own) <= 0.95 || ink(own, css(own)) <= FAINT)) continue;
        range.selectNodeContents(texts.currentNode);
        for (const r of range.getClientRects()) {
          const [l, right] = [Math.max(r.left, box.left), Math.min(r.right, box.right)];
          const [top, bottom] = [Math.max(r.top, box.top), Math.min(r.bottom, box.bottom)];
          if (right - l < 1 || bottom - top < 1) continue;
          for (const u of [0.02, 0.5, 0.98]) for (const v of [0.1, 0.5, 0.9]) {
            const [x, y] = [l + (right - l) * u, top + (bottom - top) * v];
            if (x < 0 || y < 0 || x >= width || y >= height) continue; // reported as leaving the frame
            const stack = document.elementsFromPoint(x, y);
            const at = stack.findIndex((n) => e.contains(n));
            if (at < 0 || (solid && stack.slice(0, at).some((n) => solid(n, x, y)))) return false;
            looked = true;
          }
        }
      }
      return looked;
    };
    // How long each screen of text stays (docs/video-guide.md, «Cuánto dura una pantalla con texto»): only warnings.
    // A screen ends when a text of it leaves, or changes after holding still for HOLD seconds; what is added joins it.
    // Texts left over from an ended screen are not one until something new comes: they are the rest of its way out. In the
    // screen that does come they are already read, and count no characters.
    // Code is what is in <code>/<pre> or keeps its spaces (a terminal line): with a highlighted line (.hi, <mark>,
    // [data-hi]) on screen, only the highlighted ones are read and the rest of the code is scenery. A highlighted line
    // counts twice in <code>/<pre> or if it is a command (starts with "$ " or "> "); terminal output counts once.
    // A blinking cursor at the end, or a number that runs (kit.count, a timer), is the same text: it cuts no screen.
    // The page declares neither a moving background (k) nor the images to look at (V): the minimum takes none, and the
    // maximum takes the most the guide allows (k = 1.25, V = 3), so it never asks for less than the guide would.
    const HOLD = 0.5;
    const bare = (s) => s.replace(/[|_▌▋▍▏█]+$/, '').trim();
    const same = (s) => bare(s).replace(/\d+(?:[.,' ]\d+)*/g, '0');
    const speed = /^en/i.test(document.documentElement.lang) ? 17 : 15; // characters per second
    const warnings = [];
    const flat = (e) => e.textContent.trim().replace(/\s+/g, ' ');
    const HIGHLIGHT = '.hi,mark,[data-hi]';
    const isCode = (e) => Boolean(e.closest('code,pre')) || /^(pre|pre-wrap|break-spaces)$/.test(css(e).whiteSpace);
    const codeIn = (e) => (isCode(e) ? [e] : [...e.children].flatMap(codeIn));
    const prose = (e) => Math.max(0, codeIn(e).reduce((n, c) => n - flat(c).length, flat(e).length));
    const highlighted = (e) => (isCode(e) && e.closest(HIGHLIGHT) ? [e] : [...e.querySelectorAll(HIGHLIGHT)].filter(isCode));
    const chars = (e) => {
      if (e.closest('code,pre')) return 2 * flat(e).length;
      const code = [...e.querySelectorAll('code,pre')].filter((c) => !c.parentElement.closest('code,pre'));
      return code.reduce((n, c) => n + flat(c).length, flat(e).length);
    };
    // Whether some of the text is on screen, however little: a wipe on its way counts, a clipped away one does not.
    const glimpsed = (e, r) => [0.02, 0.25, 0.5, 0.75, 0.98].some((u) => [0.2, 0.5, 0.8].some((v) =>
      document.elementsFromPoint(r.left + r.width * u, r.top + r.height * v).some((n) => e.contains(n))));
    let screen = null;
    let left = new Map(); // the texts that stayed when the last screen ended
    let counted = new Map(); // its highlighted lines, and what each one said
    const close = (end) => {
      const { start, items, marks } = screen;
      const texts = [...items].filter(([e]) => ![...items.keys()].some((o) => o !== e && o.contains(e)));
      const ready = Math.max(0, ...[...items.values()].map((i) => (i.settled ?? start) - start));
      let read = texts.reduce((n, [, i]) => n + (i.carried ? 0 : marks.size ? i.prose : i.chars), 0);
      for (const [line, text] of marks) {
        if (counted.get(line) !== text) read += (line.closest('code,pre') || /^[$>] /.test(text) ? 2 : 1) * text.length;
      }
      const min = Math.max(2, ready + 0.5 + read / speed);
      counted = marks;
      const most = Math.max(2, ready + 0.5 + 1.25 * read / speed + 3);
      const max = Math.max(1.3 * most, most + 1.5);
      const lasts = end - start;
      const what = `screen at ${start.toFixed(1)} s ("${texts[0][1].text.slice(0, 60)}") lasts ${lasts.toFixed(1)} s`;
      if (lasts + STEP / 2 < min) warnings.push(`${what}; it needs at least ${min.toFixed(1)} s`);
      else if (!voiced && lasts - STEP / 2 > max) warnings.push(`${what}; it should last at most ${max.toFixed(1)} s`);
      screen = null;
    };
    // `now`: each text on screen at second t, and whether it is complete and holds still since the step before.
    const watch = (t, now) => {
      const stays = (n, text) => n !== undefined && same(n.text) === same(text);
      for (const [e, text] of left) if (!stays(now.get(e), text)) left.delete(e);
      if (screen && [...screen.items].some(([e, i]) => !now.has(e) || (!same(now.get(e).text).startsWith(same(i.text)) && t - i.since >= HOLD - STEP / 2))) {
        // What arrives or changes right now is not left over: it opens the next screen.
        left = new Map([...now].filter(([e, n]) => screen.items.has(e) && stays(n, screen.items.get(e).text)).map(([e, n]) => [e, n.text]));
        close(t);
      }
      if (!screen) {
        if (![...now].some(([e, n]) => !left.has(e) || !stays(n, left.get(e)))) return;
        screen = { start: t, items: new Map(), marks: new Map() };
      }
      for (const [e, { text, still }] of now) {
        let item = screen.items.get(e);
        if (item && bare(item.text) === bare(text)) item.text = text; // only its cursor blinked
        else if (item?.text !== text) {
          const carried = left.has(e) && same(left.get(e)) === same(text);
          // A number that was already still long enough to be read does not put off when the screen is ready.
          const read = item && same(item.text) === same(text) && t - item.since >= HOLD - STEP / 2;
          const settled = carried ? t : read ? item.settled : null;
          screen.items.set(e, item = { text, carried, chars: chars(e), prose: prose(e), since: t, settled });
        }
        if (still) item.settled ??= t - STEP;
        for (const line of highlighted(e)) if (flat(line)) screen.marks.set(line, flat(line));
      }
    };
    const hittable = document.head.appendChild(document.createElement('style'));
    hittable.textContent = '*{pointer-events:auto!important}';
    // Rule 7: what each <img> shows, and between which frames of the video it goes to another part of its clip.
    const parts = () => new Map([...document.images].map((e) => [e, clipOf(e.src)]).filter(([, c]) => c));
    const spans = new Map();
    let last = { frame: 0, now: new Map() };
    const note = (at) => {
      const now = parts();
      const [from, to] = [last.frame, Math.min(total - 1, Math.ceil(at - 1e-6))];
      if ([...now].some(([e, c]) => last.now.has(e) && (last.now.get(e).name !== c.name || last.now.get(e).part !== c.part))) spans.set(from, to);
      last = { frame: Math.min(total - 1, Math.floor(at + 1e-6)), now };
    };
    if (!all.length) issues.add('no [data-read] text: mark every line the viewer must read');
    for (let t = 0, step = 0; t < window.video.duration; t += STEP, step++) {
      // Not the sum, which falls a rounding short of a cut that is on the step: the scene before it would still be seen.
      await seek(step * STEP < window.video.duration ? step * STEP : t);
      note(t * fps);
      for (const e of notices) if (e.textContent.trim()) written.add(e);
      const now = [];
      const reading = new Map();
      for (const e of all) {
        const s = seen.get(e);
        const r = e.getBoundingClientRect();
        const visible = r.width > 0 && getComputedStyle(e).visibility !== 'hidden' && opacity(e) > 0.95;
        const key = [r.x, r.y, r.width].map(Math.round).join();
        s.run = visible && key === s.rect && e.textContent === s.text && uncovered(e, r) ? s.run + STEP : 0;
        s.rect = key;
        s.text = e.textContent;
        s.best = Math.max(s.best, s.run);
        if (r.width > 0 && getComputedStyle(e).visibility !== 'hidden' && opacity(e) > 0.5 && flat(e) && glimpsed(e, r)) {
          reading.set(e, { text: flat(e), still: s.run > 0 });
        }
        if (!visible) continue;
        if (r.left < 0 || r.top < 0 || r.right > width + 1 || r.bottom > height + 1) issues.add(`${name(e)} leaves the frame`);
        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') issues.add(`${name(e)} overflows its box`);
        now.push([e, r]);
      }
      now.forEach(([a, x], i) => now.slice(i + 1).forEach(([b, y]) => {
        if (a.contains(b) || b.contains(a)) return;
        if (Math.min(x.right, y.right) - Math.max(x.left, y.left) > 2 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > 2) {
          issues.add(`${name(a)} overlaps ${name(b)} at ${t.toFixed(1)} s`);
        }
      }));
      watch(step * STEP, reading);
    }
    if (screen) close(window.video.duration);
    for (const [e, s] of seen) {
      const need = Math.max(0.8, e.textContent.trim().split(/\s+/).length * 0.3);
      if (s.best + STEP < need) issues.add(`${name(e)} holds still and uncovered ${s.best.toFixed(1)} s; it needs ${need.toFixed(1)} s`);
    }
    for (const e of notices) {
      const of = e.dataset.trimmed;
      const what = `<${e.localName}> with data-trimmed="${of}"`;
      if (!Object.hasOwn(clips ?? {}, of)) issues.add(`${what}: it is not a clip${clips ? `; there are ${Object.keys(clips).join(', ')}` : ': there is no video/clips.json'}`);
      if (!e.hasAttribute('data-read')) issues.add(`${what} has no data-read: add it, so that there is time to read it`);
      if (!written.has(e)) issues.add(`${what} has no text: say that there is a cut in the wait`);
    }
    await seek((total - 1) / fps);
    note(total - 1);
    // Rule 7, frame by frame where a part changed. Going back is a clip shown again, not a wait left out.
    for (const [from, to] of spans) {
      let before;
      for (let at = from; at <= to; at++) {
        await seek(at / fps);
        const { solid, sees } = await look();
        const now = parts();
        const tells = new Set(notices.filter((e) => uncovered(e, e.getBoundingClientRect(), solid)).map((e) => e.dataset.trimmed));
        const seen = new Set([...now.keys()].filter(sees));
        for (const [e, { name: clip, part }] of now) {
          const old = before?.now.get(e);
          if (old?.name !== clip || old.part >= part || !before.seen.has(e) || !seen.has(e) || (before.tells.has(clip) && tells.has(clip))) continue;
          issues.add(`clip "${clip}" skips a wait at second ${(at / fps).toFixed(2)} and nothing on screen says so: add a text with data-read and data-trimmed="${clip}", in view before and after that jump`);
        }
        before = { now, tells, seen };
      }
    }
    hittable.remove();
    return { issues: [...issues], warnings };
  }, { width, height, total, voiced });
}

// Nothing may paint over a visible <img> unless it, or an ancestor that does not hold that image, says data-over.
// Real stacking order: points of whatever paints are looked up with elementsFromPoint, which follows z-index, clips and shapes.
async function covers(page) {
  return page.evaluate(async ({ width, height }) => {
    const STEP = 0.1;
    const { FAINT, css, opacity, alpha, ink, matrix, move, pixel, steps, grid, meet, some, look } = window.gwEngine.sight;
    const { clipOf } = window.gwEngine;
    // Asked at every step, not remembered: a class can add a ::before or ::after later.
    const hasPseudo = (e) => ['::before', '::after'].some((k) => !['none', 'normal'].includes(css(e, k).content));
    const REPLACED = 'canvas,video,iframe,object,embed,input,textarea,select,meter,progress,image,use,foreignObject';

    // What an element paints: one function per kind, which gives the points of the screen to look at over an image box.
    const paints = (e, s) => {
      const list = [];
      if (e instanceof SVGGeometryElement) {
        const stroke = alpha(s.stroke) * Number(s.strokeOpacity) > FAINT && parseFloat(s.strokeWidth) > 0;
        const fill = alpha(s.fill) * Number(s.fillOpacity) > FAINT;
        if (!stroke && !fill) return list;
        const m = e.getScreenCTM();
        if (!m) return list;
        if (stroke) {
          let points;
          list.push((box) => {
            if (!points) {
              const total = e.getTotalLength();
              const scale = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1;
              const n = Math.min(1500, Math.ceil((total * scale) / 6) + 1);
              // Dashes: the hit test ignores them, so gaps are skipped here.
              const unit = e.pathLength.baseVal > 0 ? total / e.pathLength.baseVal : 1;
              let dash = s.strokeDasharray === 'none' ? [] : s.strokeDasharray.split(/[\s,]+/).map((v) => parseFloat(v) * unit);
              if (dash.length % 2) dash = [...dash, ...dash];
              const round = dash.reduce((a, b) => a + b, 0);
              const drawn = (at) => {
                if (!(round > 0)) return true;
                let r = (((at + parseFloat(s.strokeDashoffset) * unit) % round) + round) % round;
                for (let k = 0; k < dash.length; k++) { if (r < dash[k]) return k % 2 === 0; r -= dash[k]; }
                return false;
              };
              points = [];
              for (let k = 0; k < n; k++) {
                const at = (total * (k + 0.5)) / n;
                if (!drawn(at)) continue;
                const q = e.getPointAtLength(at);
                points.push(move(m, q.x, q.y));
              }
            }
            return points.filter(([x, y]) => x >= box.left && x <= box.right && y >= box.top && y <= box.bottom);
          });
        }
        if (fill) {
          const back = m.inverse();
          list.push((box) => grid(meet(e.getBoundingClientRect(), box)).filter(([x, y]) => e.isPointInFill(new DOMPoint(...move(back, x, y)))));
        }
        return list;
      }
      const texts = [...e.childNodes].filter((n) => n.nodeType === 3 && n.data.trim());
      if (texts.length && ink(e, s) > FAINT) {
        list.push((box) => texts.flatMap((n) => {
          const range = document.createRange();
          range.selectNodeContents(n);
          return [...range.getClientRects()].map((r) => meet(r, box)).filter(some).flatMap(grid);
        }));
      }
      if (e.matches(REPLACED) || alpha(s.backgroundColor) > FAINT || s.backgroundImage !== 'none') {
        list.push((box) => [...e.getClientRects()].map((r) => meet(r, box)).filter(some).flatMap(grid));
      } else if (!(e instanceof SVGElement) || e.matches('svg')) {
        const [t, r, b, l] = ['Top', 'Right', 'Bottom', 'Left'].map((k) => (alpha(s[`border${k}Color`]) > FAINT ? parseFloat(s[`border${k}Width`]) : 0));
        if (t || r || b || l) {
          list.push((box) => {
            const m = matrix(e).inverse(); // local 0,0 is the inner corner of the border
            const [L, T] = [-e.clientLeft, -e.clientTop];
            const [R, B] = [L + (e.offsetWidth || e.clientWidth), T + (e.offsetHeight || e.clientHeight)];
            const [xs, ys] = [steps(L, R, 6, 300), steps(T, B, 6, 300)];
            const points = [];
            if (t) points.push(...xs.map((x) => [x, T + t / 2]));
            if (b) points.push(...xs.map((x) => [x, B - b / 2]));
            if (l) points.push(...ys.map((y) => [L + l / 2, y]));
            if (r) points.push(...ys.map((y) => [R - r / 2, y]));
            return points.map(([x, y]) => move(m, x, y)).filter(([x, y]) => x >= box.left && x <= box.right && y >= box.top && y <= box.bottom);
          });
        }
      }
      // Where a ::before or ::after is cannot be asked: its element is looked up over the whole image.
      if (hasPseudo(e)) list.push((box) => grid(box));
      return list;
    };
    const declared = (e, img) => { for (let n = e; n && !n.contains(img); n = n.parentElement) if (n.hasAttribute('data-over')) return true; return false; };
    const file = (e) => (clipOf(e.src) ? `clip "${clipOf(e.src).name}"` : (e.currentSrc || e.src).startsWith('data:') ? 'data: image' : decodeURIComponent((e.currentSrc || e.src).split(/[?#]/)[0].split('/').pop()));
    const label = (e) => {
      const own = e.closest('[id]');
      const tag = e.tagName.toLowerCase();
      const text = [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim()) ? ` "${e.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)}"` : '';
      const kind = e.classList.length ? `${tag}.${[...e.classList].join('.')}` : tag;
      return own === e ? `${tag}#${e.id}` : (own ? `#${own.id} ${kind}` : kind) + text;
    };

    const found = new Map(); // what covers -> image -> steps
    const hittable = document.head.appendChild(document.createElement('style'));
    hittable.textContent = '*{pointer-events:auto!important}';
    for (let step = 0; step * STEP < window.video.duration; step++) {
      await window.gwEngine.seek(step * STEP);
      const { images, solid } = await look();
      if (!images.length) continue;
      for (const e of document.body.querySelectorAll('*')) {
        if (e.matches('img,script,style,template')) continue;
        const targets = images.filter((i) => !declared(e, i.e));
        if (!targets.length) continue;
        const s = css(e);
        if (s.visibility === 'hidden' || s.display === 'none') continue;
        const kinds = paints(e, s);
        if (!kinds.length || opacity(e) <= FAINT) continue;
        for (const i of targets) {
          let hit = false;
          for (const points of kinds) {
            for (const [x, y] of points(i.box)) {
              if (pixel(i, x, y) < 0.2) continue;
              const stack = document.elementsFromPoint(x, y);
              const [top, under] = [stack.indexOf(e), stack.indexOf(i.e)];
              if (top < 0 || under < 0) continue;
              if (top > under) break; // the order of two elements is the same at every point
              if (stack.slice(top + 1, under).some((n) => solid(n, x, y))) continue; // the image is already hidden there
              hit = true;
              break;
            }
            if (hit) break;
          }
          if (!hit) continue;
          const [over, img] = [label(e), file(i.e)];
          if (!found.has(over)) found.set(over, new Map());
          const by = found.get(over);
          if (!by.has(img)) by.set(img, new Set());
          by.get(img).add(step);
        }
      }
    }
    hittable.remove();
    const spans = (set) => {
      const out = [];
      for (const n of [...set].sort((a, b) => a - b)) {
        if (out.length && n === out.at(-1)[1] + 1) out.at(-1)[1] = n; else out.push([n, n]);
      }
      return out.map(([a, b]) => (a === b ? `${(a * STEP).toFixed(1)}` : `${(a * STEP).toFixed(1)}-${(b * STEP).toFixed(1)}`)).join(', ');
    };
    return [...found].map(([over, by]) => `${over} paints over ${[...by].map(([img, set]) => `${img} at ${spans(set)} s`).join('; ')}: put it behind, or declare it with data-over`);
  }, { width, height });
}

// Chrome does not paint again what moves by a tiny fraction of a pixel, as a camera does when it starts or stops: the frame
// would depend on the second its page drew before. Taken out of the page and put back, everything is painted anew.
const frame = async (page, t) => {
  await page.evaluate(async (s) => {
    await window.gwEngine.seek(s);
    const { style } = document.documentElement;
    const [was, how] = [style.getPropertyValue('display'), style.getPropertyPriority('display')];
    style.setProperty('display', 'none', 'important');
    document.documentElement.getBoundingClientRect();
    style.setProperty('display', was, how);
  }, t);
  return page.screenshot({ type: 'jpeg', quality: 95 });
};

async function stills(page, duration) {
  if (!times?.trim()) fail('give the seconds to look at, for example 1.2,4,9.5');
  const list = times.split(',').map((x) => {
    const n = x.trim() ? Number(x) : NaN;
    return n >= 0 && n < duration ? n : fail(`stills: "${x}" is not a second of the video; use numbers from 0 to less than ${duration}`);
  });
  const cells = [];
  for (const t of list) cells.push(`<figure><img src="data:image/jpeg;base64,${(await frame(page, t)).toString('base64')}"><figcaption>${t} s</figcaption></figure>`);
  await settled();
  const sheet = await browser.newPage({ viewport: { width: 1600, height: 100 } });
  await sheet.setContent(`<style>body{margin:8px;display:grid;grid-template-columns:repeat(2,1fr);gap:8px;font:16px sans-serif}figure{margin:0}img{width:100%;display:block}</style>${cells.join('')}`);
  mkdirSync(work, { recursive: true });
  await sheet.screenshot({ path: join(work, 'stills.jpg'), type: 'jpeg', quality: 82, fullPage: true });
  console.log(join(work, 'stills.jpg'));
}

// Everything is written in video/work/ and moved to media/ at the end: a render that fails leaves the previous video as it was.
async function render(page, poster, total, sound) {
  mkdirSync(work, { recursive: true });
  const heard = master(sound, work); // a sound that cannot be right stops here, before the frames are drawn
  const cover = await frame(page, poster);
  writeFileSync(join(work, 'poster.jpg'), cover);
  const picture = join(work, 'picture.mp4');
  ffmpeg = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-threads', '4', picture],
  { stdio: ['pipe', 'inherit', 'inherit'] });
  let over = false;
  const done = new Promise((r) => {
    ffmpeg.on('error', (e) => r(e.code === 'ENOENT' ? 'ffmpeg not found; install it' : `ffmpeg: ${e.message}`));
    ffmpeg.on('close', (code, signal) => r(code === 0 ? '' : `ffmpeg ended with ${code ?? signal}`));
  }).then((reason) => { over = true; return reason; });
  ffmpeg.stdin.on('error', () => {}); // EPIPE: ffmpeg is gone, and `done` says why

  // Workers draw interleaved frames; they are written in order. Frame 0 is the poster, for the thumbnail.
  await Promise.all(Array.from({ length: WORKERS - 1 }, open));
  for (let i = 0; i < total && !over; i += pages.length) {
    const batch = await Promise.all(pages.map((pg, k) => (i + k >= total ? null : i + k === 0 ? cover : frame(pg, (i + k) / FPS))));
    for (const b of batch) {
      if (b && !over && !ffmpeg.stdin.write(b)) await Promise.race([done, new Promise((r) => { ffmpeg.stdin.once('drain', r); })]);
    }
  }
  ffmpeg.stdin.end();
  const reason = await done;
  if (reason) fail(reason);
  await settled();

  const frames = framesOf(picture);
  if (frames !== total) fail(`${picture} has ${frames} frames, expected ${total}`);
  finish(picture, total, sound, heard);
  rmSync(picture);
  renameSync(join(work, 'poster.jpg'), join(piece, 'media', 'poster.jpg'));
}

const framesOf = (file) => Number(probe('-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', file).split(',')[0]);

const voiceFile = () => ['wav', 'flac', 'mp3', 'ogg'].map((e) => join(piece, 'video', `voice.${e}`)).find((f) => existsSync(f));

// The narration is never cut: every recording of video/voices.json is heard whole in `file`.
function voiceCheck(file) {
  const voice = voiceFile();
  if (!voice) return [];
  const list = join(piece, 'video', 'voices.json');
  if (!existsSync(list)) return [`${list} is missing: list there the recordings of the narration, in order, so it can be checked that none is split`];
  return voiceIssues(file ?? voice, list);
}

function finish(picture, total, sound, mastered) {
  mkdirSync(work, { recursive: true });
  const out = join(work, 'video.mp4');
  const heard = mount(sound, picture, out, work, mastered);
  const split = voiceCheck(out);
  if (split.length) fail(`the voice of ${out} is wrong\n- ${split.join('\n- ')}`); // the previous video stays
  const [media, { size: bytes }] = [join(piece, 'media'), statSync(out)];
  mkdirSync(media, { recursive: true });
  renameSync(out, join(media, 'video.mp4'));
  console.log(`${join(media, 'video.mp4')}: ${total} frames, ${(total / FPS).toFixed(2)} s, ${(bytes / 1e6).toFixed(1)} MB; ${heard}`);
}

async function main() {
  clips = await readClips(piece, FPS);
  browser = await playwright().chromium.launch();
  const page = await open();
  const video = await page.evaluate(() => ({
    duration: window.video.duration, poster: window.video.poster, cuts: typeof CUTS === 'undefined' ? null : CUTS,
  }));
  const { duration, poster, cuts } = video;
  if (!Number.isFinite(duration) || duration <= 0) fail(`window.video.duration is ${duration}; it must be a number of seconds greater than 0`);
  if (!Number.isFinite(poster) || poster < 0 || poster >= duration) fail(`window.video.poster is ${poster}; it must be a second from 0 to less than ${duration}`);
  if (mode === 'stills') return stills(page, duration);

  const total = Math.round(duration * FPS);
  if (mode === 'brief') return console.log(request(piece, basename(piece), total / FPS, cuts));
  const film = join(piece, 'media', 'video.mp4');
  if (mode === 'mix') {
    if (!existsSync(film)) fail(`${film} does not exist: render it first`);
    if (framesOf(film) !== total) fail(`${film} has ${framesOf(film)} frames and the page ${total}: render it again`);
  }
  // With a narration, the voice says how long a screen stays: no maximum.
  const read = mode === 'mix' ? { issues: [], warnings: [] } : await check(page, total, Boolean(voiceFile()));
  for (const w of read.warnings) console.error(`warning: ${w}`);
  const issues = mode === 'mix' ? [] : [...read.issues, ...await covers(page)];
  await settled();
  const sound = await prepare(piece, total / FPS, cuts);
  for (const w of sound.warnings) console.error(`warning: ${w}`);
  issues.push(...sound.issues);
  const unheard = sound.silent ? [] : voiceCheck();
  issues.push(...unheard);
  // Only here: an old video must not stop `render` or `mix` from making it again.
  if (mode === 'check' && existsSync(film)) {
    const old = verify(film, sound.silent).issues;
    if (!sound.silent && !unheard.length) old.push(...voiceCheck(film));
    if (old.length) issues.push(`${film}: ${old.join(', ')}; render it again, or mix`);
  }
  if (issues.length) fail(`${issues.length} to fix\n- ${issues.join('\n- ')}`);
  if (mode === 'mix') return finish(film, total, sound);
  console.log(`check OK: ${duration} s, ${total} frames, ${width}x${height}`);
  return mode === 'render' ? render(page, poster, total, sound) : undefined;
}

// One line for each `render` that ends, well or badly, for the hours of the scoreboard (docs/marcador.md).
function logRender(ok) {
  const seconds = process.uptime();
  const line = { at: new Date(Date.now() - seconds * 1000).toISOString(), seconds: Math.round(seconds * 10) / 10, ok };
  try {
    appendFileSync(join(piece, 'video', 'renders.jsonl'), `${JSON.stringify(line)}\n`);
  } catch (e) {
    console.error(`warning: the render time was not written: ${e.message}`);
  }
}

let error;
try { await main(); } catch (e) { error = e; }
ffmpeg?.kill();
await browser?.close().catch(() => {});
if (mode === 'render') logRender(!error);
if (error) die(error.message);
process.exit(0);
