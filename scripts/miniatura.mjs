#!/usr/bin/env node
// Saca la miniatura de un vídeo de <pieza>/video/miniatura.html y la comprueba. Qué exige y qué mide, en docs/miniatura.md.
//
//     node scripts/miniatura.mjs <pieza> [--vertical]
//     node scripts/miniatura.mjs es=<pieza> [en=<pieza>…] [--vertical]
//
// Sale en 0 si va bien, aunque haya avisos, 1 si hay fallos y 2 si no puede leer las entradas.
import { mkdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const MOBILE = 336;      // ancho de la miniatura en un móvil
const SMALLEST = 12;     // cuerpo mínimo, en px, a ese ancho
const CONTRAST = 3;      // contraste mínimo
const WORST = 0.05;      // el contraste es el del percentil 5: el ruido de unos pocos píxeles no decide
const WORDS = 4;
const CORNER = [0.15, 0.12]; // la esquina de la duración: ancho y alto, en tanto por uno
const USAGE = 'Uso: node scripts/miniatura.mjs <pieza> [--vertical]\n     node scripts/miniatura.mjs es=<pieza> [en=<pieza>…] [--vertical]';

class Unreadable extends Error {}

function arguments_(argv) {
  const vertical = argv.includes('--vertical');
  const rest = argv.filter((a) => a !== '--vertical');
  const unknown = rest.find((a) => a.startsWith('--'));
  if (unknown) throw new Unreadable(`opción desconocida «${unknown}».\n${USAGE}`);
  if (!rest.length) throw new Unreadable(`falta la pieza.\n${USAGE}`);
  const named = rest.map((a) => /^([a-z]{2,3})=(.*)$/s.exec(a));
  if (rest.length > 1 && named.some((m) => !m)) throw new Unreadable(`con varias piezas, cada una va como idioma=pieza.\n${USAGE}`);
  const pieces = named[0] ? named.map((m) => ({ language: m[1], piece: m[2] })) : [{ language: null, piece: rest[0] }];
  const seen = new Map();
  for (const { language, piece } of pieces) {
    if (!piece || !statSync(piece, { throwIfNoEntry: false })?.isDirectory()) {
      throw new Unreadable(`no existe la carpeta de la pieza «${piece}».`);
    }
    if (pieces.filter((p) => p.language === language).length > 1) throw new Unreadable(`el idioma «${language}» está repetido.`);
    const id = statSync(piece);
    const key = `${id.dev}:${id.ino}`;
    if (seen.has(key)) throw new Unreadable(`«${seen.get(key)}» y «${language}» van a la misma carpeta: una pisaría a la otra.`);
    seen.set(key, language);
  }
  return { pieces, vertical };
}

// JSON.parse se queda con el último de dos campos iguales sin decir nada.
function repeatedKey(source) {
  const open = [];
  for (const [token, colon] of source.matchAll(/"(?:\\.|[^"\\])*"(\s*:)?|[{}[\]]/g)) {
    if (token === '{' || token === '[') open.push(new Set());
    else if (token === '}' || token === ']') open.pop();
    else if (colon) {
      const key = JSON.parse(token.slice(0, -colon.length));
      if (open.at(-1).has(key)) return key;
      open.at(-1).add(key);
    }
  }
  return null;
}

// El texto que tiene que leerse en cada pieza.
function expected(pieces) {
  const file = join(pieces[0].piece, 'plan.json');
  let source;
  let plan;
  try {
    source = readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
    plan = JSON.parse(source);
  } catch (e) {
    throw new Unreadable(`no puedo leer ${file}: ${e.message}`);
  }
  const repeated = repeatedKey(source);
  if (repeated !== null) throw new Unreadable(`plan.json: el campo «${repeated}» está repetido.`);
  const text = plan?.thumbnail?.text;
  const object = text !== null && typeof text === 'object' && !Array.isArray(text);
  if (!object && typeof text !== 'string') throw new Unreadable('plan.json: «thumbnail.text» tiene que ser un texto, o un objeto {"es": "…", "en": "…"}.');
  if (pieces.length > 1 && !object) throw new Unreadable('plan.json: con varios idiomas, «thumbnail.text» tiene que ser un objeto {"es": "…", "en": "…"}.');
  if (object && !pieces[0].language && Object.keys(text).length !== 1) {
    throw new Unreadable('plan.json: «thumbnail.text» trae varios idiomas (o ninguno): pide cada uno como idioma=pieza.');
  }
  return pieces.map((p) => {
    const value = !object ? text : p.language ? (Object.hasOwn(text, p.language) ? text[p.language] : undefined) : Object.values(text)[0];
    if (value === undefined) throw new Unreadable(`plan.json: «thumbnail.text» no tiene el idioma «${p.language}».`);
    if (typeof value !== 'string' || !value.trim()) throw new Unreadable(`plan.json: «thumbnail.text»${p.language ? ` de «${p.language}»` : ''} tiene que ser un texto, y no vacío.`);
    return { ...p, text: value };
  });
}

function playwright() {
  for (const d of [process.env.GW_PLAYWRIGHT_DIR, process.cwd()].filter(Boolean)) {
    try { return createRequire(join(resolve(d), 'x.js'))('playwright'); } catch { /* next */ }
  }
  throw new Unreadable('no encuentro Playwright: pon en GW_PLAYWRIGHT_DIR una carpeta que lo tenga.');
}

const plain = (text) => text.normalize('NFC').replace(/[\s\u00AD\u200B]/g, '').toUpperCase().toLowerCase();

// En la página: cada trozo de texto que puede verse, con las cajas de sus líneas y su cuerpo efectivo.
function textsOfPage() {
  // Lo que un transform (y `scale`, `zoom`) encoge o agranda una letra, medido en el centro del elemento.
  const factor = (el) => {
    let f = 1;
    for (; el; el = el.parentElement) {
      const s = getComputedStyle(el);
      f *= Number(s.zoom) || 1;
      if (s.scale !== 'none') {
        const [x, y = x] = s.scale.split(' ').map((v) => Math.abs(parseFloat(v) / (v.endsWith('%') ? 100 : 1)));
        f *= Math.min(x, y);
      }
      if (s.transform === 'none') continue;
      const m = new DOMMatrix(s.transform);
      const [ox, oy] = s.transformOrigin.split(' ').map(parseFloat);
      const at = (dx, dy) => {
        const p = m.transformPoint(new DOMPoint((el.offsetWidth || 0) / 2 - ox + dx, (el.offsetHeight || 0) / 2 - oy + dy));
        return [p.x / p.w, p.y / p.w];
      };
      const [a, b, c] = [at(0, 0), at(1, 0), at(0, 1)];
      f *= Math.min(Math.hypot(b[0] - a[0], b[1] - a[1]), Math.hypot(c[0] - a[0], c[1] - a[1]));
    }
    return f;
  };
  const found = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const el = node.parentElement;
    const text = node.data.trim();
    if (!text || el.closest('script,style,noscript,template,title,desc')) continue;
    const style = getComputedStyle(el);
    const svg = el instanceof SVGElement;
    const paint = svg ? style.fill : style.webkitTextFillColor;
    const clear = paint === 'none' || /^rgba\(.*, 0\)$|\/ 0\)$/.test(paint);
    if (clear && !/text/.test(style.backgroundClip)) {
      // Que las fotos de la máscara no la pinten: taparía a la letra que sí se ve.
      el.setAttribute('data-gw-clear', '');
      continue;
    }
    let shows = style.visibility === 'visible';
    for (let e = el; e && shows; e = e.parentElement) shows = getComputedStyle(e).opacity !== '0';
    if (!shows) continue;
    const range = document.createRange();
    range.setStart(node, node.data.indexOf(text));
    range.setEnd(node, node.data.indexOf(text) + text.length);
    const boxes = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0)
      .map((r) => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom }));
    // Fuera del cuadro por completo no se ve.
    if (!boxes.some((r) => r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight)) continue;
    let size = parseFloat(style.fontSize);
    if (svg) {
      const m = el.getCTM();
      let outer = el;
      while (outer.parentElement instanceof SVGElement) outer = outer.parentElement;
      size *= (m ? Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d)) : 1) * factor(outer);
    } else size *= factor(el);
    found.push({ text, boxes, size });
  }
  return found;
}

// En una página en blanco: con las cuatro fotos, qué trozos se ven y qué contraste tienen.
async function measure({ shots, texts, worst }) {
  const [real, black, white, behind] = await Promise.all(shots.map(async (data) => {
    const image = new Image();
    image.src = `data:image/png;base64,${data}`;
    await image.decode();
    const canvas = new OffscreenCanvas(image.width, image.height);
    const context = canvas.getContext('2d', { willReadFrequently: true });
    context.drawImage(image, 0, 0);
    return context.getImageData(0, 0, image.width, image.height);
  }));
  const linear = Array.from({ length: 256 }, (_, v) => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4));
  const light = (d, i) => 0.2126 * linear[d[i]] + 0.7152 * linear[d[i + 1]] + 0.0722 * linear[d[i + 2]];
  return texts.map(({ boxes }) => {
    const pixels = [];
    let most = 0;
    for (const box of boxes) {
      for (let y = Math.max(0, Math.floor(box.top)); y < Math.min(real.height, box.bottom); y++) {
        for (let x = Math.max(0, Math.floor(box.left)); x < Math.min(real.width, box.right); x++) {
          const i = (y * real.width + x) * 4;
          // Lo que cambia al pintar la letra de negro o de blanco es lo que la letra cubre.
          const cover = Math.max(...[0, 1, 2].map((c) => Math.abs(white.data[i + c] - black.data[i + c])));
          if (cover < 8) continue;
          most = Math.max(most, cover);
          pixels.push([i, cover]);
        }
      }
    }
    if (!pixels.length) return null;
    const ratios = pixels.filter(([, cover]) => cover >= most * 0.9).map(([i]) => {
      const a = light(real.data, i);
      const b = light(behind.data, i);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    }).sort((a, b) => a - b);
    return ratios[Math.floor(ratios.length * worst)];
  });
}

async function shrink({ data, width, height }) {
  let image = new Image();
  image.src = `data:image/jpeg;base64,${data}`;
  await image.decode();
  // De mitad en mitad, para que no salgan dientes.
  for (let w = image.width; ;) {
    w = Math.max(width, Math.ceil(w / 2));
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = w === width ? height : Math.round((w * height) / width);
    const context = canvas.getContext('2d');
    context.imageSmoothingQuality = 'high';
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    if (w === width) return canvas.toDataURL('image/jpeg', 0.92).split(',')[1];
    image = canvas;
  }
}

const paintText = (colour) => `*,*::before,*::after{color:${colour}!important;-webkit-text-fill-color:${colour}!important;`
  + '-webkit-text-stroke-width:0!important;text-shadow:none!important;text-decoration-color:transparent!important;transition:none!important}'
  + `svg text,svg text *{fill:${colour}!important;stroke:none!important}`
  + '[data-gw-clear][data-gw-clear]{color:transparent!important;-webkit-text-fill-color:transparent!important;fill:transparent!important}';

// Abre la página en un idioma, la comprueba y la fotografía.
async function shoot(browser, source, { language, text }, named, width, height) {
  const failures = [];
  const warnings = [];
  const problems = new Set();
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, serviceWorkers: 'block' });
  context.setDefaultTimeout(60000);
  try {
    await context.route(/^(https?|wss?|ftp):/i, (route) => { problems.add(`pide algo a la red: ${route.request().url()}`); return route.abort(); });
    await context.routeWebSocket(/.*/, (socket) => { problems.add(`pide algo a la red: ${socket.url()}`); socket.close(); });
    const page = await context.newPage();
    page.on('pageerror', (e) => problems.add(`error de JavaScript: ${e.message}`));
    page.on('requestfailed', (r) => {
      // ERR_ABORTED: la página quitó el elemento antes de que llegara su archivo.
      if (/^(file|data|blob):/.test(r.url()) && r.failure()?.errorText !== 'net::ERR_ABORTED') problems.add(`no carga: ${r.url()}`);
    });
    await page.goto(pathToFileURL(source).href + (named ? `#${language}` : ''));
    const broken = await page.evaluate(async () => {
      const bad = [];
      await document.fonts.ready;
      await Promise.all([...document.fonts].map((f) => f.load().catch(() => bad.push(`no carga la fuente «${f.family}»`))));
      await Promise.all([...document.images].filter((i) => i.getAttribute('src') !== null)
        .map((i) => i.decode().catch(() => bad.push(`no carga la imagen «${i.getAttribute('src').slice(0, 80)}»`))));
      await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
      return bad;
    });
    broken.forEach((b) => problems.add(b));
    if (problems.size) return { failures: [...problems], warnings };

    const texts = await page.evaluate(textsOfPage);
    const jpeg = await page.screenshot({ type: 'jpeg', quality: 92, animations: 'disabled' });
    const shot = async (colour) => (await page.screenshot({ scale: 'css', animations: 'disabled', ...(colour && { style: paintText(colour) }) })).toString('base64');
    const shots = [await shot(), await shot('#000'), await shot('#fff'), await shot('transparent')];
    const blank = await context.newPage();
    const ratios = await blank.evaluate(measure, { shots, texts, worst: WORST });
    const mobile = await blank.evaluate(shrink, { data: jpeg.toString('base64'), width: MOBILE, height: Math.round((MOBILE * height) / width) });
    failures.push(...problems);

    const seen = texts.map((t, i) => ({ ...t, ratio: ratios[i] })).filter((t) => t.ratio !== null);
    const shown = seen.map((t) => t.text).join(' ').replace(/\s+/g, ' ');
    if (plain(shown) !== plain(text)) failures.push(`el texto que se ve es «${shown}» y el plan dice «${text}»`);
    for (const t of seen) {
      const out = Math.max(...t.boxes.map((r) => Math.max(-r.left, -r.top, r.right - width, r.bottom - height)));
      if (out > 0.5) failures.push(`«${t.text}» se sale del cuadro ${Math.ceil(out)} px`);
      const small = (t.size * MOBILE) / width;
      if (small < SMALLEST - 0.01) failures.push(`«${t.text}» queda en ${small.toFixed(1)} px de cuerpo a ${MOBILE} px de ancho; el mínimo es ${SMALLEST}`);
      if (t.ratio < CONTRAST) failures.push(`«${t.text}» tiene un contraste de ${(Math.floor(t.ratio * 100) / 100).toFixed(2)}:1 con su fondo; el mínimo es ${CONTRAST}:1`);
    }
    const words = text.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
    if (words > WORDS) warnings.push(`${words} palabras; más de ${WORDS} no se leen de un vistazo`);
    const [x, y] = [width * (1 - CORNER[0]), height * (1 - CORNER[1])];
    if (seen.some((t) => t.boxes.some((r) => r.right > x && r.bottom > y))) {
      warnings.push('hay texto en la esquina inferior derecha, donde YouTube pone la duración');
    }
    return { failures, warnings, jpeg, mobile: Buffer.from(mobile, 'base64') };
  } finally {
    await context.close();
  }
}

// Escribe todos los [ruta, datos] o ninguno.
function writeAll(outputs) {
  const temporaries = [];
  const done = [];
  try {
    for (const [path, data] of outputs) {
      mkdirSync(dirname(path), { recursive: true });
      if (statSync(path, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`${path} es una carpeta`);
      temporaries.push(`${path}.miniatura.tmp`);
      writeFileSync(temporaries.at(-1), data);
    }
    for (const [path] of outputs) {
      let old = null;
      if (statSync(path, { throwIfNoEntry: false })) {
        old = `${path}.miniatura.old`;
        renameSync(path, old);
      }
      done.push([path, old]);
      renameSync(`${path}.miniatura.tmp`, path);
    }
  } catch (e) {
    for (const [path, old] of done.reverse()) {
      if (old) renameSync(old, path);
      else rmSync(path, { force: true });
    }
    temporaries.forEach((t) => rmSync(t, { force: true }));
    throw new Unreadable(`no puedo escribir (todo queda como estaba): ${e.message}`);
  }
  done.forEach(([, old]) => old && rmSync(old, { force: true }));
}

async function main(argv) {
  const { pieces, vertical } = arguments_(argv);
  const wanted = expected(pieces);
  const source = join(pieces[0].piece, 'video', 'miniatura.html');
  if (!statSync(source, { throwIfNoEntry: false })?.isFile()) {
    console.error(`fallo: falta la página ${source}`);
    return 1;
  }
  const [width, height] = vertical ? [1080, 1920] : [1920, 1080];
  const browser = await playwright().chromium.launch({ args: ['--host-resolver-rules=MAP * ~NOTFOUND'] })
    .catch((e) => { throw new Unreadable(`Chromium no arranca: ${e.message.split('\n')[0]}`); });
  const results = [];
  try {
    for (const w of wanted) results.push({ ...w, ...await shoot(browser, source, w, Boolean(w.language), width, height) });
  } finally {
    await browser.close();
  }
  const label = (r) => (r.language ? `${r.language}: ` : '');
  for (const r of results) r.warnings.forEach((w) => console.log(`aviso: ${label(r)}${w}`));
  const failures = results.flatMap((r) => r.failures.map((f) => `fallo: ${label(r)}${f}`));
  if (failures.length) {
    console.error(`${failures.join('\n')}\nNo se ha escrito nada.`);
    return 1;
  }
  const outputs = results.flatMap((r) => [
    [join(r.piece, 'media', 'miniatura.jpg'), r.jpeg],
    [join(r.piece, 'video', 'work', 'miniatura-movil.jpg'), r.mobile],
  ]);
  writeAll(outputs);
  for (const [path, data] of outputs) console.log(`${path} (${Math.ceil(data.length / 1024)} kB)`);
  return 0;
}

try {
  process.exitCode = await main(process.argv.slice(2));
} catch (e) {
  console.error(`error: ${e instanceof Unreadable ? e.message : e.stack}`);
  process.exitCode = 2;
}
