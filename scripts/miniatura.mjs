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

const MOBILE = 336;      // ancho de la miniatura en un móvil (criterio nuestro)
const SMALLEST = 12;     // cuerpo mínimo, en px, a ese ancho
const CONTRAST = 3;      // contraste mínimo
const WORST = 0.05;      // el contraste es el del percentil 5: el ruido de unos pocos píxeles no decide
const WORDS = 4;
const CORNER = [0.15, 0.12]; // la esquina de la duración (criterio nuestro): ancho y alto, en tanto por uno
const LIMIT = Number(process.env.GW_MINIATURA_PLAZO) || 30; // segundos que se espera a la página en cada paso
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

// En la página: las animaciones, donde las deja la foto (las que acaban, al final; las demás, quitadas).
function settle() {
  for (const animation of document.getAnimations()) {
    try {
      if (animation.effect?.getComputedTiming().endTime === Infinity) animation.cancel();
      else animation.finish();
    } catch { animation.cancel(); }
  }
}

// En la página: espera las fuentes y las imágenes (las de la página, las de fondo y las de SVG) y dice cuáles no cargan.
async function load(limit) {
  const bad = [];
  const within = (promise, failure) => new Promise((done) => {
    const timer = setTimeout(() => { bad.push(failure); done(); }, limit);
    promise.then(done, () => { bad.push(failure); done(); }).finally(() => clearTimeout(timer));
  });
  const name = (url) => url.split('/').pop().slice(0, 80);
  await within(document.fonts.ready, 'no acaban de cargar las fuentes');
  await Promise.all([...document.fonts].map((f) => within(f.load(), `no carga la fuente «${f.family}»`)));
  const images = [...document.images].filter((i) => i.getAttribute('src') !== null);
  // Una imagen «lazy» que no se ve no se pediría nunca.
  images.forEach((i) => { i.loading = 'eager'; });
  const waits = images.map((i) => within(i.decode(), `no carga la imagen «${i.getAttribute('src').slice(0, 80)}»`));
  const urls = new Set();
  for (const el of document.querySelectorAll('*')) {
    for (const pseudo of [null, '::before', '::after']) {
      for (const [, url] of getComputedStyle(el, pseudo).backgroundImage.matchAll(/url\("((?:\\.|[^"\\])*)"\)/g)) urls.add(url.replace(/\\(.)/g, '$1'));
    }
    const href = el instanceof SVGImageElement && el.href.baseVal;
    if (href) urls.add(new URL(href, document.baseURI).href);
  }
  for (const url of urls) {
    const image = new Image();
    image.src = url;
    waits.push(within(image.decode(), `no carga la imagen de fondo «${name(url)}»`));
  }
  await Promise.all(waits);
  await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
  return bad;
}

// En la página: cada trozo de texto que puede verse, con las cajas de sus líneas y su cuerpo efectivo.
function textsOfPage() {
  const up = function* (el) { for (; el; el = el.parentElement) yield el; };
  // Lo que un transform (y `scale`, `zoom`) encoge o agranda una letra, medido en el centro del elemento. De un SVG
  // para arriba lo dice su matriz de pantalla, que ya cuenta los `viewBox` y lo de sus antepasados.
  const factor = (el) => {
    let f = 1;
    for (const e of up(el)) {
      if (e instanceof SVGGraphicsElement) {
        const m = e.getScreenCTM();
        return f * (m ? Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d)) : 1);
      }
      const s = getComputedStyle(e);
      f *= Number(s.zoom) || 1;
      if (s.scale !== 'none') {
        const [x, y = x] = s.scale.split(' ').map((v) => Math.abs(parseFloat(v) / (v.endsWith('%') ? 100 : 1)));
        f *= Math.min(x, y);
      }
      if (s.transform === 'none') continue;
      const m = new DOMMatrix(s.transform);
      f *= Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d));
    }
    return f;
  };
  const solid = (e) => {
    const s = getComputedStyle(e);
    return s.perspective !== 'none' || (s.transform !== 'none' && !new DOMMatrix(s.transform).is2D)
      || (s.rotate !== 'none' && s.rotate.includes(' '));
  };
  const transparent = (colour) => colour === 'none' || /^rgba\(.*, 0\)$|\/ 0\)$/.test(colour);
  // La primera familia que pide el texto, si no está ni en la página ni en el equipo.
  const generic = /^(serif|sans-serif|monospace|cursive|fantasy|system-ui|ui-[a-z-]+|math|emoji|fangsong|-apple-system)$/i;
  const context = document.createElement('canvas').getContext('2d');
  const wide = (font) => { context.font = `72px ${font}`; return context.measureText('mmmmmmmmmmlli1WQ@&').width; };
  const declared = new Set([...document.fonts].map((f) => f.family.replace(/^["']|["']$/g, '').toLowerCase()));
  // La letra que pone el navegador a quien no pide ninguna no es una falta.
  const probe = document.body.appendChild(document.createElement('span'));
  probe.style.setProperty('font-family', 'initial', 'important');
  const unasked = getComputedStyle(probe).fontFamily;
  probe.remove();
  const missing = (list) => {
    if (list === unasked) return null;
    const [first] = /^\s*("(?:\\.|[^"])*"|[^,]+)/.exec(list).slice(1);
    const family = first.trim().replace(/^"|"$/g, '');
    if (generic.test(family) || declared.has(family.toLowerCase())) return null;
    return ['monospace', 'serif'].every((fallback) => wide(`${first}, ${fallback}`) === wide(fallback)) ? family : null;
  };
  const found = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const el = node.parentElement;
    const text = node.data.trim();
    if (!text || el.closest('script,style,noscript,template,title,desc')) continue;
    const style = getComputedStyle(el);
    const svg = el instanceof SVGElement;
    let edge = false;
    if (transparent(svg ? style.fill : style.webkitTextFillColor) && ![...up(el)].some((e) => /text/.test(getComputedStyle(e).backgroundClip))) {
      // Que las fotos de la máscara no la pinten: taparía a la letra que sí se ve.
      el.setAttribute('data-gw-clear', '');
      const stroke = svg ? [style.stroke, style.strokeWidth] : [style.webkitTextStrokeColor, style.webkitTextStrokeWidth];
      const shadows = style.textShadow === 'none' ? [] : style.textShadow.match(/[a-z]+\([^)]*\)/g) ?? [];
      edge = (parseFloat(stroke[1]) > 0 && !transparent(stroke[0])) || shadows.some((c) => !transparent(c));
      if (!edge) continue;
    }
    if (style.visibility !== 'visible' || [...up(el)].some((e) => getComputedStyle(e).opacity === '0')) continue;
    const range = document.createRange();
    range.setStart(node, node.data.indexOf(text));
    range.setEnd(node, node.data.indexOf(text) + text.length);
    const boxes = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0)
      .map((r) => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom }));
    // Fuera del cuadro por completo no se ve.
    if (!boxes.some((r) => r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight)) continue;
    const size = [...up(el)].some(solid) ? null : parseFloat(style.fontSize) * factor(el);
    found.push({ text, boxes, size, edge, font: missing(style.fontFamily) });
  }
  return found;
}

// En la página: cambia en línea, que manda sobre cualquier `!important` de la hoja, lo que una foto no quiere ver: el
// borde y la sombra siempre y, con `colour`, el relleno de las letras. `colour` indefinido lo deja como estaba.
function paint(colour) {
  for (const [el, style] of window.gwStyles ?? []) {
    if (style === null) el.removeAttribute('style');
    else el.setAttribute('style', style);
  }
  window.gwStyles = [];
  if (colour === undefined) return;
  const all = [...document.querySelectorAll('*')].filter((el) => el.style);
  // Primero se lee todo: lo que se cambia en un padre se hereda.
  const clips = new Set(all.filter((el) => /text/.test(getComputedStyle(el).backgroundClip)));
  for (const el of all) {
    window.gwStyles.push([el, el.getAttribute('style')]);
    const set = (name, value) => el.style.setProperty(name, value, 'important');
    const fill = el.hasAttribute('data-gw-clear') ? 'transparent' : colour;
    const svgText = el instanceof SVGElement && el.closest('text');
    set('transition', 'none');
    set('-webkit-text-stroke-width', '0');
    set('text-shadow', 'none');
    if (svgText) set('stroke', 'none');
    if (!fill) continue;
    set('-webkit-text-fill-color', fill);
    set('text-decoration-color', 'transparent');
    if (svgText) set('fill', fill);
    if (clips.has(el)) {
      set('background-image', 'none');
      set('background-color', 'transparent');
    }
  }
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
  const cover = (x, y) => {
    if (x < 0 || y < 0 || x >= real.width || y >= real.height) return 0;
    const i = (y * real.width + x) * 4;
    // Lo que cambia al pintar la letra de negro o de blanco es lo que la letra cubre.
    return Math.max(Math.abs(white.data[i] - black.data[i]), Math.abs(white.data[i + 1] - black.data[i + 1]),
      Math.abs(white.data[i + 2] - black.data[i + 2]));
  };
  return texts.map(({ boxes, edge }) => {
    if (edge) return null;
    const inside = [];
    const touched = [];
    let most = 0;
    for (const box of boxes) {
      for (let y = Math.max(0, Math.floor(box.top)); y < Math.min(real.height, box.bottom); y++) {
        for (let x = Math.max(0, Math.floor(box.left)); x < Math.min(real.width, box.right); x++) {
          const c = cover(x, y);
          if (c < 6) continue;
          const i = (y * real.width + x) * 4;
          most = Math.max(most, c);
          touched.push([i, c]);
          // Dentro de la letra, atenuada o no, los vecinos cubren parecido; en el borde suavizado cambian de golpe.
          const near = Math.max(4, c * 0.1);
          const like = (a, b) => Math.abs(cover(a, b) - c) <= near;
          if (like(x - 1, y) && like(x + 1, y) && like(x, y - 1) && like(x, y + 1)) inside.push(i);
        }
      }
    }
    if (!touched.length) return null;
    // Una letra tan fina que no tiene interior: lo más cubierto.
    const chosen = inside.length ? inside : touched.filter(([, c]) => c >= most * 0.9).map(([i]) => i);
    const ratios = chosen.map((i) => {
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

// Lo que no se puede cambiar en línea: los pseudoelementos.
const paintPseudo = (colour) => '*::before,*::after{-webkit-text-stroke-width:0!important;text-shadow:none!important;transition:none!important'
  + `${colour ? `;color:${colour}!important;-webkit-text-fill-color:${colour}!important` : ''}}`;

class Late extends Error {}

function within(promise, seconds, what) {
  let timer;
  const late = new Promise((_, fail) => { timer = setTimeout(() => fail(new Late(what)), seconds * 1000); });
  return Promise.race([promise, late]).finally(() => clearTimeout(timer));
}

// Abre la página en un idioma, la comprueba y la fotografía.
async function shoot(browser, source, { language, text }, named, width, height) {
  const failures = [];
  const warnings = [];
  const problems = new Set();
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, serviceWorkers: 'block' });
  context.setDefaultTimeout(LIMIT * 1000);
  // Cada paso, con su plazo: una página que no responde no deja la orden colgada.
  const step = (what, promise) => within(promise, LIMIT, what);
  try {
    await context.route(/^(https?|wss?|ftp):/i, (route) => { problems.add(`pide algo a la red: ${route.request().url()}`); return route.abort(); });
    await context.routeWebSocket(/.*/, (socket) => { problems.add(`pide algo a la red: ${socket.url()}`); socket.close(); });
    const page = await context.newPage();
    page.on('pageerror', (e) => problems.add(`error de JavaScript: ${e.message}`));
    page.on('requestfailed', (r) => {
      // ERR_ABORTED: la página quitó el elemento antes de que llegara su archivo.
      if (/^(file|data|blob):/.test(r.url()) && r.failure()?.errorText !== 'net::ERR_ABORTED') problems.add(`no carga: ${r.url()}`);
    });
    await step('cargarla', page.goto(pathToFileURL(source).href + (named ? `#${language}` : '')));
    const broken = await step('esperar sus fuentes e imágenes', page.evaluate(load, LIMIT * 700));
    broken.forEach((b) => problems.add(b));
    if (problems.size) return { failures: [...problems], warnings };

    await step('parar sus animaciones', page.evaluate(settle));
    const texts = await step('leer su texto', page.evaluate(textsOfPage));
    const jpeg = await step('fotografiarla', page.screenshot({ type: 'jpeg', quality: 92, animations: 'disabled' }));
    const shots = [];
    for (const colour of [null, '#000', '#fff', 'transparent']) {
      await step('pintarla', page.evaluate(paint, colour));
      const shot = await step('fotografiarla', page.screenshot({ scale: 'css', animations: 'disabled', style: paintPseudo(colour) }));
      shots.push(shot.toString('base64'));
    }
    await step('dejarla como estaba', page.evaluate(paint));
    const blank = await context.newPage();
    const ratios = await step('medir el contraste', blank.evaluate(measure, { shots, texts, worst: WORST }));
    const mobile = await step('reducirla', blank.evaluate(shrink, { data: jpeg.toString('base64'), width: MOBILE, height: Math.round((MOBILE * height) / width) }));
    failures.push(...problems);

    const seen = texts.map((t, i) => ({ ...t, ratio: ratios[i] })).filter((t) => t.edge || t.ratio !== null);
    const shown = seen.map((t) => t.text).join(' ').replace(/\s+/g, ' ');
    if (plain(shown) !== plain(text)) failures.push(`el texto que se ve es «${shown}» y el plan dice «${text}»`);
    for (const t of seen) {
      const out = Math.max(...t.boxes.map((r) => Math.max(-r.left, -r.top, r.right - width, r.bottom - height)));
      if (out > 0.5) failures.push(`«${t.text}» se sale del cuadro ${Math.ceil(out)} px`);
      if (t.size === null) warnings.push(`no sé medir el tamaño de «${t.text}» (está en 3D): míralo en miniatura-movil.jpg`);
      else if ((t.size * MOBILE) / width < SMALLEST - 0.01) {
        failures.push(`«${t.text}» queda en ${((t.size * MOBILE) / width).toFixed(1)} px de cuerpo a ${MOBILE} px de ancho; el mínimo es ${SMALLEST}`);
      }
      if (t.edge) failures.push(`«${t.text}» solo se ve por su borde o su sombra: dale relleno`);
      else if (t.ratio < CONTRAST) failures.push(`«${t.text}» tiene un contraste de ${(Math.floor(t.ratio * 100) / 100).toFixed(2)}:1 con su fondo; el mínimo es ${CONTRAST}:1`);
    }
    for (const font of new Set(seen.map((t) => t.font).filter(Boolean))) {
      warnings.push(`no existe la fuente «${font}» y sale otra: míralo en miniatura-movil.jpg`);
    }
    const words = text.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
    if (words > WORDS) warnings.push(`${words} palabras; más de ${WORDS} no se leen de un vistazo`);
    const [x, y] = [width * (1 - CORNER[0]), height * (1 - CORNER[1])];
    if (seen.some((t) => t.boxes.some((r) => r.right > x && r.bottom > y))) {
      warnings.push('hay texto en la esquina inferior derecha, donde YouTube pone la duración');
    }
    return { failures, warnings, jpeg, mobile: Buffer.from(mobile, 'base64') };
  } catch (e) {
    if (!(e instanceof Late) && e.name !== 'TimeoutError') throw e;
    const what = e instanceof Late ? e.message : 'cargarla';
    return { failures: [...problems, `la página no responde: han pasado ${LIMIT} s al ${what}`], warnings };
  } finally {
    await within(context.close(), 5).catch(() => {});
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
    // Si no se cierra, se sale a la fuerza: al salir, Playwright mata su navegador.
    await within(browser.close(), 10).catch(() => { setTimeout(() => process.exit(process.exitCode), 1000); });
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
