#!/usr/bin/env node
// Saca de la voz los tiempos de la pieza. Con un WAV nuevo en voz/es/NN.wav basta copiarlo y ejecutar, desde la raíz:
//   node <pieza>/video/montar.mjs   (y después, video.mjs check y render)
// Monta los dos idiomas. Español: cuts.js, voice.wav, sound.json y los from/to de ../plan.json. Inglés: lo mismo en
// ../en/ (que comparte index.html, letras e imágenes por enlaces; voz en voz/en/, texto en guion-en.txt). Subtítulos,
// los dos en ../media/. Render: video.mjs render <pieza> y video.mjs render <pieza>/en. No genera voz: la frase sin
// WAV queda en silencio, con la duración estimada de LANGS.
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const VIDEO = dirname(fileURLToPath(import.meta.url));
const PIECE = dirname(VIDEO);
const ROOT = join(VIDEO, '../../../../../..');
// Segundos estimados de las frases sin voz (es, 2,6 palabras por segundo; en, 3, como la voz entregada).
const LANGS = { es: { 3: 16.5, 6: 12.3, 7: 7.7, 8: 10.7 }, en: { 3: 14, 4: 12, 5: 8, 6: 12.5, 8: 10 } };

const ANTES = 0.2; // la voz entra esto después del corte
// La voz NUNCA se parte: cada WAV suena entero y seguido (error del 2026-12-28: silencios metidos a media frase). Cada
// cosa aparece cuando la voz la nombra; si la pantalla pide más tiempo, se le da solo entre escenas y hasta HUECO[1].
const HUECO = [1, 1.4]; // segundos sin voz entre una frase y la siguiente, ya contado el silencio de los propios WAV
const LEE = 0.3;
const REPOSO = 1.5;
// De la escena 5 al final, menos espera (segundo pedido de la persona).
const FINAL = { desde: 4, lee: 0.23, reposo: 1.2 };
const CORTINA = 0.3; // lo que la transición tapa antes del cambio de escena
// Los textos en pantalla, tal cual están en index.html: de ahí salen las palabras de cada pantalla.
const T = new Function(`return ${/const T=(\{[\s\S]*?\n\}\});\n/.exec(readFileSync(join(VIDEO, 'index.html'), 'utf8'))[1]}`)();
const round = (x) => Math.round(x * 100) / 100;
const run = (p, a) => execFileSync(p, a, { encoding: 'utf8' });

// Las pantallas de cada escena. at: trozo de la frase (es, en) con el que entra la pantalla; ev: lo que aparece dentro, cada cosa con el trozo de frase que la nombra;
// tail: segundos desde lo último que entra hasta que el texto está completo; text: las claves de T que se leen.
const PANTALLAS = [
  [
    { text: ['a', 'cut'], ev: { s1cut: ['se acaba', 'session runs'] } },
    { mark: 's1b', at: ['Abres otra', 'You open'], ev: { s1q: ['y te pregunta', 'and it asks'] }, text: ['b', 'q'] },
  ],
  [{ ev: { s2log: ['una bitácora', 'a log'], s2rules: ['unas reglas', 'some rules'], s2hooks: ['unos ganchos', 'and a few'] }, text: ['name', 'root', 'items'] }],
  [
    { ev: { s3cmd: ['clonas', 'you clone'] }, tail: 0.95, text: ['title', 'term', 'clone'] },
    { mark: 's3b', at: ['y le pides', 'and ask your'], text: ['agent', 'ask'] },
    { mark: 's3c', at: ['Averigua', 'It works out'], ev: { s3r1: ['con qué comando', 'which command'], s3r2: ['y cuál', 'and which branch'], s3r3: ['y te pregunta', 'and asks you'] }, text: ['does', 'found'] },
  ],
  [
    { ev: { s4code: ['un diez', 'ten percent'] }, tail: 1.3, text: ['title', 'file', 'code'] },
    { mark: 's4b', at: ['El agente', 'The agent'], ev: { s4rej: ['lo escribe', 'writes it'] }, text: ['term', 'bad'] },
    { mark: 's4c', at: ['Lo añade', 'It adds'], ev: { s4in: ['Lo añade', 'It adds'] }, tail: 0.55, text: ['good', 'goodNote'] },
  ],
  [{ ev: { s5a: ['Intenta', 'It tries'], s5b: ['Antes de salir', 'The tests run'], s5c: ['y una falla', 'and one fails'], s5d: ['con dos', 'you get the discount'], s5e: ['No se sube', 'Nothing is pushed'] }, tail: 0.55, text: ['title', 'term', 'rows'] }],
  [
    { tail: 1.8, text: ['title', 'log', 'logrows'] },
    { mark: 's6clear', at: ['limpias', 'you clear'], tail: 0.9, text: ['chat', 'clear'] },
    { mark: 's6empty', at: ['La conversación', 'The conversation'], text: [] },
    { mark: 's6back', at: ['al arrancar', 'on startup'], ev: { s6fail: ['qué falló', 'what failed'], s6next: ['qué toca', 'what to do'] }, tail: 0.3, text: ['back'] },
  ],
  [
    { tail: 1.4, text: ['fixTitle', 'file', 'code'] },
    { mark: 's7b', at: ['lo sube', 'pushes'], ev: { s7ok: ['y esta vez', 'and this time'] }, tail: 0.75, text: ['term', 'green'] },
    { mark: 's7c', at: ['¿Y directo', 'Straight to main'], ev: { s7no: ['Todavía no', 'Not yet'] }, tail: 0.75, text: ['title', 'main'] },
  ],
  [
    { ev: { s8note: ['saltarse', 'lets you skip'] }, text: ['title', 'term', 'cmd', 'note'] },
    { mark: 's8b', at: ['Y la', 'And the automatic'], ev: { s8other: ['a otro agente', 'with any other'] }, tail: 0.55, text: ['auto', 'other'] },
  ],
  [{ ev: { s9lic: ['Es libre', 'It\'s open'], s9url: ['está en GitHub', 'on GitHub'] }, text: ['name', 'url', 'lic'] }],
];
const words = (...texts) => texts.flat(3).join(' ').split(/\s+/).map((w) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '')).filter(Boolean);
const silences = (f, noise, min) => {
  const log = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', f, '-af', `silencedetect=noise=${noise}dB:d=${min}`, '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const s = [...log.matchAll(/silence_start: (-?[\d.]+)/g)].map((m) => Number(m[1]));
  return [...log.matchAll(/silence_end: ([\d.]+)/g)].map((m, i) => [s[i], Number(m[1])]);
};

// Dónde empieza y acaba de oírse una grabación.
const edges = (f, d) => {
  const l = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=noise=-38dB:d=0.2', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const s = [...l.matchAll(/silence_start: (-?[\d.]+)/g)].map((m) => Number(m[1]));
  const e = [...l.matchAll(/silence_end: ([\d.]+)/g)].map((m) => Number(m[1]));
  return [s[0] <= 0.05 ? e[0] : 0, e.at(-1) >= d - 0.05 ? s.at(-1) : d];
};

function montar(lang, ESTIMADA) {
const OUT = lang === 'es' ? VIDEO : join(PIECE, lang, 'video');
if (lang !== 'es') {
  mkdirSync(OUT, { recursive: true });
  for (const name of ['index.html', 'fonts', 'img', 'logo.svg']) {
    if (!existsSync(join(OUT, name))) symlinkSync(`../../video/${name}`, join(OUT, name));
  }
}
const wavs = PANTALLAS.map((_, i) => join(VIDEO, 'voz', lang, `0${i + 1}.wav`));
const dur = wavs.map((f, i) => {
  if (existsSync(f)) return Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]));
  if (!ESTIMADA[i + 1]) throw new Error(`falta ${f}`);
  return ESTIMADA[i + 1];
});
const spoken = wavs.map((f, i) => (existsSync(f) ? edges(f, dur[i]) : [0, dur[i]]));
const L = T[lang];
const script = readFileSync(join(VIDEO, `guion-${lang}.txt`), 'utf8').trim().split('\n');
const li = lang === 'es' ? 0 : 1;
const inner = {};
const screens = []; // para el informe: [marca, segundos con el texto completo, los que pide]
const start = [0];
PANTALLAS.forEach((parts, i) => {
  const d = dur[i];
  const line = script[i];
  const pauses = existsSync(wavs[i]) ? silences(wavs[i], -35, 0.15) : [];
  // Dónde suena un trozo de la frase: su parte proporcional en palabras y, con WAV, el arranque de habla más cercano.
  const used = new Map(); // arranque de habla -> la frase que lo tomó: dos cosas distintas no entran a la vez
  const voz = (phrase) => {
    const k = line.indexOf(phrase);
    if (k < 0) throw new Error(`${lang} ${i + 1}: «${phrase}» no está en la frase`);
    const lead = pauses[0]?.[0] <= 0.05 ? pauses[0][1] : 0;
    const guess = lead + ((d - lead) * line.slice(0, k).split(/\s+/).filter(Boolean).length) / line.split(/\s+/).length;
    // Tras un signo hay pausa y se busca más lejos; en medio de una oración, solo pegada a la estimación.
    const reach = /(^|[.,:;?!]\s*)$/.test(line.slice(0, k)) ? 1.4 : 0.55;
    const near = pauses.filter(([, e]) => e < d - 0.3 && Math.abs(e - guess) <= reach && (used.get(e) ?? phrase) === phrase).sort((x, y) => Math.abs(x[1] - guess) - Math.abs(y[1] - guess))[0];
    if (near) used.set(near[1], phrase);
    return { v: near ? near[1] : guess };
  };
  if (process.env.GW_ANCLAS) for (const p of parts) for (const [m, ph] of [[p.mark, p.at], ...Object.entries(p.ev ?? {})]) if (ph) console.log(`${lang} ${i + 1} ${m ?? p.mark} «${ph[li]}» ${round(voz(ph[li]).v)} s de ${d}`);
  const at = (v) => ANTES + v;
  const said = new Set(words(line));
  const seen = new Set();
  let done = 0; // segundo (en la escena) con la pantalla anterior completa
  let ask = 0;
  let last = null;
  const close = (mark, when) => screens.push([`${i + 1}:${mark}`, round(when - done), round(ask)]);
  parts.forEach((part, k) => {
    let from = 0;
    if (k) {
      const cut = voz(part.at[li]);
      from = at(cut.v);
      inner[part.mark] = from;
      close(last, from);
    }
    let shown = from;
    let prev = -Infinity; // las marcas van en el orden del guion: una sin pausa propia no adelanta a la anterior
    for (const [mark, phrase] of Object.entries(part.ev ?? {})) {
      prev = Math.max(voz(phrase[li]).v, prev + 0.6);
      inner[mark] = at(prev);
      shown = Math.max(shown, inner[mark]);
    }
    done = shown + (part.tail ?? 0.35);
    const texts = words(part.text.map((key) => L[`s${i + 1}`][key]));
    const fresh = texts.filter((w) => !said.has(w) && !seen.has(w)).length;
    texts.forEach((w) => seen.add(w));
    const [lee, reposo] = i >= FINAL.desde ? [FINAL.lee, FINAL.reposo] : [LEE, REPOSO];
    ask = texts.length ? lee * fresh + reposo : 0;
    last = part.mark ?? `s${i + 1}`;
  });
  const base = spoken[i][1] - (spoken[i + 1]?.[0] ?? 0);
  // El cierre se queda quieto 3 s; las demás escenas dejan de hueco lo que pida la lectura, dentro de HUECO.
  const len = i === 8 ? Math.max(d + 3, done + ask + CORTINA + 1.5) : base + Math.min(HUECO[1], Math.max(HUECO[0], done + ask + CORTINA - base));
  close(last, len - (i < 8 ? CORTINA : 0));
  for (const part of parts) for (const mark of [part.mark, ...Object.keys(part.ev ?? {})]) if (mark) inner[mark] = round(start[i] + inner[mark]);
  start.push(start[i] + len);
});
const end = Math.ceil(start[9]);
if (end > start[9]) screens.at(-1)[1] = round(screens.at(-1)[1] + end - start[9]);
start[9] = end;

const cuts = {};
dur.forEach((d, i) => { cuts[`s${i + 1}`] = round(start[i]); cuts[`v${i + 1}`] = round(start[i] + ANTES); cuts[`d${i + 1}`] = round(d); });
Object.assign(cuts, inner, { end, ...(lang === 'es' ? {} : { lang }) });
writeFileSync(join(OUT, 'cuts.js'), `// Generado por montar.mjs a partir de la voz: no editar a mano.\nglobalThis.CUTS = ${JSON.stringify(cuts, null, 2)};\n`);

// La voz: cada frase entra en su escena, entera. voices.json dice qué grabaciones lleva: video.mjs render comprueba en
// el mp4 que cada una suena seguida.
const have = wavs.map((f, i) => [f, i]).filter(([f]) => existsSync(f));
const out = join(OUT, 'voice.wav');
run('ffmpeg', ['-v', 'error', '-y', ...have.flatMap(([f]) => ['-i', f]), '-filter_complex',
  `${have.map(([, i], n) => `[${n}:a]aresample=24000,adelay=${Math.round((start[i] + ANTES) * 1000)}:all=1[a${n}]`).join(';')};${have.map((_, n) => `[a${n}]`).join('')}amix=inputs=${have.length}:normalize=0,apad=whole_dur=${end}[a]`,
  '-map', '[a]', '-t', String(end), '-ac', '1', '-c:a', 'pcm_s16le', '-bitexact', out]);
writeFileSync(join(OUT, 'voices.json'), `${JSON.stringify(have.map(([f]) => relative(OUT, f)))}\n`);

// Pausas largas: los huecos de las frases que faltan y los márgenes de las entregadas. Se declaran; no se rellenan.
const log = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', out, '-af', 'silencedetect=noise=-45dB:d=1.2', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
const at = (k) => [...log.matchAll(new RegExp(`silence_${k}: (-?[\\d.]+)`, 'g'))].map((m) => round(Math.min(end, Math.max(0, Number(m[1])))));
const ends = at('end');
const config = join(OUT, 'sound.json');
const sound = existsSync(config) ? JSON.parse(readFileSync(config, 'utf8')) : {};
// Las pausas de la voz solo se declaran mientras no hay música; con ella quedan las escritas a mano, que van por marcas.
const music = ['wav', 'flac', 'mp3', 'ogg'].some((e) => existsSync(join(OUT, `music.${e}`)));
sound.silences = music
  ? (sound.silences ?? []).filter((s) => typeof s.from === 'string' || typeof s.to === 'string')
  : at('start').map((from, i) => ({ from, to: ends[i] ?? end }));
writeFileSync(config, `${JSON.stringify(sound)}\n`);

// Subtítulos: el texto aprobado (guion-es.txt), con los tiempos del sonido de cada frase.
mkdirSync(join(VIDEO, 'work'), { recursive: true });
mkdirSync(join(PIECE, 'media'), { recursive: true });
const tsv = join(VIDEO, 'work/tiempos.tsv');
writeFileSync(tsv, `frase\tinicio_s\tfin_s\n${dur.map((d, i) => {
  const [a, b] = spoken[i];
  return `${i + 1}\t${round(start[i] + ANTES + a)}\t${round(start[i] + ANTES + b)}`;
}).join('\n')}\n`);
const srt = join(PIECE, `media/subtitulos-${lang}.srt`);
process.stdout.write(run('python3', [join(ROOT, 'scripts/subtitulos.py'), join(VIDEO, `guion-${lang}.txt`), tsv, out, srt, '--rehacer']));
rmSync(tsv);

const source = join(PIECE, 'plan.json');
const plan = join(dirname(OUT), 'plan.json'); // el inglés sale de una copia del español, con sus tiempos
let n = 0;
writeFileSync(plan, readFileSync(source, 'utf8').replace(/"from": [\d.]+, "to": [\d.]+/g, () => { n++; return `"from": ${cuts[`s${n}`]}, "to": ${n < 9 ? cuts[`s${n + 1}`] : end}`; }));
console.log(`${lang}: pantalla, s con el texto completo / s que pide: ${screens.map((x) => `${x[0]} ${x[1]}/${x[2]}`).join(' · ')}`);
console.log(`${lang}: ${end} s; sin voz: ${wavs.map((f, i) => (existsSync(f) ? '' : `0${i + 1}`)).filter(Boolean).join(', ') || 'ninguna'}`);
}
for (const [lang, estimada] of Object.entries(LANGS)) montar(lang, estimada);
