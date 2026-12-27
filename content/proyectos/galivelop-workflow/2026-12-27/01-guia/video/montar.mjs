#!/usr/bin/env node
// Saca de la voz los tiempos de la pieza. Con un WAV nuevo en voz/es/NN.wav basta copiarlo y ejecutar, desde la raíz:
//   node <pieza>/video/montar.mjs   (y después, video.mjs check y render)
// Monta los dos idiomas. Español: cuts.js, voice.wav, sound.json y los from/to de ../plan.json. Inglés: lo mismo en
// ../en/ (que comparte index.html, letras e imágenes por enlaces; voz en voz/en/, texto en guion-en.txt). Subtítulos,
// los dos en ../media/. Render: video.mjs render <pieza> y video.mjs render <pieza>/en. No genera voz: la frase sin
// WAV queda en silencio, con la duración estimada de LANGS.
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const VIDEO = dirname(fileURLToPath(import.meta.url));
const PIECE = dirname(VIDEO);
const ROOT = join(VIDEO, '../../../../../..');
// Segundos estimados de las frases sin voz (es, 2,6 palabras por segundo; en, 3, como la voz entregada).
const LANGS = { es: { 3: 16.5, 6: 12.3, 7: 7.7, 8: 10.7 }, en: { 3: 14, 4: 12, 5: 8, 6: 12.5, 8: 10 } };
const AIRE = [0.4, 0.4, 0.2, 0.4, 0.4, 0.6, 0.4, 0.2, 3]; // lo que cada escena dura de más sobre su frase (el cierre, quieto 3 s)
const ANTES = 0.2; // la voz entra esto después del corte
// Ritmo de lectura (pedido de la persona). Cada cosa aparece cuando la voz la nombra; el tiempo de leer se compra
// después, con la pantalla completa y quieta: LEE por palabra nueva (ni dicha por la voz ni vista antes en la escena)
// más REPOSO. Si la voz sigue y no da, se le mete un silencio al empezar la frase siguiente; la voz no se cambia.
const LEE = 0.3;
const REPOSO = 1.5;
// De la escena 5 al final, menos espera: con el ritmo de arriba el vídeo quedaba muy largo (segundo pedido de la persona).
const FINAL = { desde: 4, lee: 0.23, reposo: 1.2 };
const CORTINA = 0.3; // lo que la transición tapa antes del cambio de escena
// Los textos en pantalla, tal cual están en index.html: de ahí salen las palabras de cada pantalla.
const T = new Function(`return ${/const T=(\{[\s\S]*?\n\}\});\n/.exec(readFileSync(join(VIDEO, 'index.html'), 'utf8'))[1]}`)();
const round = (x) => Math.round(x * 100) / 100;
const run = (p, a) => execFileSync(p, a, { encoding: 'utf8' });

// Las pantallas de cada escena. at: trozo de la frase (es, en) con el que entra la pantalla; hold: dónde se puede parar la
// voz para dejar leer la anterior (si no, at); ev: lo que aparece dentro, cada cosa con el trozo de frase que la nombra;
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
    { mark: 's4b', hold: ['El agente', 'The agent'], at: ['y hace el commit', 'and commits'], ev: { s4rej: ['Rechazado', 'Rejected'] }, text: ['term', 'bad'] },
    { mark: 's4c', at: ['Lo añade', 'It adds'], ev: { s4in: ['y entra', 'and the commit goes'] }, tail: 0.55, text: ['good', 'goodNote'] },
  ],
  [{ ev: { s5a: ['Intenta', 'It tries'], s5b: ['Antes de salir', 'The tests run'], s5c: ['y una falla', 'and one fails'], s5d: ['con dos', 'you get the discount'], s5e: ['No se sube', 'Nothing is pushed'] }, tail: 0.55, text: ['title', 'term', 'rows'] }],
  [
    { tail: 1.8, text: ['title', 'log', 'logrows'] },
    { mark: 's6clear', hold: ['Y aquí', 'And now'], at: ['limpias', 'you clear'], tail: 0.9, text: ['chat', 'clear'] },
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

function montar(lang, ESTIMADA) {
const OUT = lang === 'es' ? VIDEO : join(PIECE, lang, 'video');
if (lang !== 'es') {
  mkdirSync(OUT, { recursive: true });
  for (const name of ['index.html', 'fonts', 'img', 'logo.svg']) {
    if (!existsSync(join(OUT, name))) symlinkSync(`../../video/${name}`, join(OUT, name));
  }
}
const wavs = AIRE.map((_, i) => join(VIDEO, 'voz', lang, `0${i + 1}.wav`));
const dur = wavs.map((f, i) => {
  if (existsSync(f)) return Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]));
  if (!ESTIMADA[i + 1]) throw new Error(`falta ${f}`);
  return ESTIMADA[i + 1];
});
const L = T[lang];
const script = readFileSync(join(VIDEO, `guion-${lang}.txt`), 'utf8').trim().split('\n');
const li = lang === 'es' ? 0 : 1;
const inner = {};
const holds = []; // {i: escena, pos: segundo de la frase, s: silencio metido}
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
    return near ? { v: near[1], cut: near[1] - Math.min(0.12, (near[1] - near[0]) / 2) } : { v: guess, cut: Math.max(0, guess - 0.05) };
  };
  if (process.env.GW_ANCLAS) for (const p of parts) for (const [m, ph] of [[p.mark, p.at], ...Object.entries(p.ev ?? {})]) if (ph) console.log(`${lang} ${i + 1} ${m ?? p.mark} «${ph[li]}» ${round(voz(ph[li]).v)} s de ${d}`);
  const mine = [];
  const at = (v) => ANTES + v + mine.filter((h) => h.pos <= v).reduce((a, h) => a + h.s, 0);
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
      const hold = part.hold ? voz(part.hold[li]) : cut;
      const short = done + ask - at(cut.v);
      if (short > 0 && ask) mine.push({ i, pos: hold.cut, s: round(short) });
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
  const voiceEnd = at(d);
  const len = Math.max(voiceEnd - ANTES + AIRE[i], done + ask + (i === 8 ? CORTINA + 1.5 : CORTINA));
  close(last, len - (i < 8 ? CORTINA : 0));
  for (const part of parts) for (const mark of [part.mark, ...Object.keys(part.ev ?? {})]) if (mark) inner[mark] = round(start[i] + inner[mark]);
  holds.push(...mine);
  start.push(start[i] + len);
});
const end = Math.ceil(start[9]);
if (end > start[9]) screens.at(-1)[1] = round(screens.at(-1)[1] + end - start[9]);
start[9] = end;

const cuts = {};
dur.forEach((d, i) => { cuts[`s${i + 1}`] = round(start[i]); cuts[`v${i + 1}`] = round(start[i] + ANTES); cuts[`d${i + 1}`] = round(d); });
Object.assign(cuts, inner, { end, ...(lang === 'es' ? {} : { lang }) });
writeFileSync(join(OUT, 'cuts.js'), `// Generado por montar.mjs a partir de la voz: no editar a mano.\nglobalThis.CUTS = ${JSON.stringify(cuts, null, 2)};\n`);

// La voz: cada frase entra en su escena, partida donde se le mete un silencio. Con held=false sale sin esos silencios
// (y las escenas, más juntas): sobre esa se hacen los subtítulos.
const before = (i) => holds.filter((h) => h.i < i).reduce((a, h) => a + h.s, 0);
const voice = (out, held) => {
  const have = wavs.map((f, i) => [f, i]).filter(([f]) => existsSync(f));
  const chains = [];
  const labels = [];
  have.forEach(([, i], n) => {
    const mine = held ? holds.filter((h) => h.i === i) : [];
    const edges = [0, ...mine.map((h) => h.pos), dur[i]];
    if (mine.length) chains.push(`[${n}:a]asplit=${edges.length - 1}${edges.slice(1).map((_, k) => `[i${n}_${k}]`).join('')}`);
    let shift = start[i] + ANTES - (held ? 0 : before(i));
    edges.slice(1).forEach((to, k) => {
      if (k) shift += mine[k - 1].s;
      chains.push(`${mine.length ? `[i${n}_${k}]` : `[${n}:a]`}atrim=${round(edges[k])}:${to},asetpts=PTS-STARTPTS,aresample=24000,adelay=${Math.round((shift + edges[k]) * 1000)}:all=1[a${n}_${k}]`);
      labels.push(`[a${n}_${k}]`);
    });
  });
  const total = round(end - (held ? 0 : before(9)));
  run('ffmpeg', ['-v', 'error', '-y', ...have.flatMap(([f]) => ['-i', f]), '-filter_complex',
    `${chains.join(';')};${labels.join('')}amix=inputs=${labels.length}:normalize=0,apad=whole_dur=${total}[a]`,
    '-map', '[a]', '-t', String(total), '-ac', '1', '-c:a', 'pcm_s16le', '-bitexact', out]);
};
const out = join(OUT, 'voice.wav');
voice(out, true);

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
const edges = (f, d) => {
  const l = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=noise=-38dB:d=0.2', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const s = [...l.matchAll(/silence_start: (-?[\d.]+)/g)].map((m) => Number(m[1]));
  const e = [...l.matchAll(/silence_end: ([\d.]+)/g)].map((m) => Number(m[1]));
  return [s[0] <= 0.05 ? e[0] : 0, e.at(-1) >= d - 0.05 ? s.at(-1) : d];
};
mkdirSync(join(VIDEO, 'work'), { recursive: true });
mkdirSync(join(PIECE, 'media'), { recursive: true });
const tsv = join(VIDEO, 'work/tiempos.tsv');
writeFileSync(tsv, `frase\tinicio_s\tfin_s\n${dur.map((d, i) => {
  const [a, b] = existsSync(wavs[i]) ? edges(wavs[i], d) : [0, d];
  return `${i + 1}\t${round(start[i] - before(i) + ANTES + a)}\t${round(start[i] - before(i) + ANTES + b)}`;
}).join('\n')}\n`);
const flat = join(VIDEO, 'work/voz-seguida.wav');
voice(flat, false);
const srt = join(PIECE, `media/subtitulos-${lang}.srt`);
process.stdout.write(run('python3', [join(ROOT, 'scripts/subtitulos.py'), join(VIDEO, `guion-${lang}.txt`), tsv, flat, srt, '--rehacer']));
const gaps = holds.map((h) => [start[h.i] - before(h.i) + ANTES + h.pos, h.s]);
writeFileSync(srt, readFileSync(srt, 'utf8').replace(/(\d\d):(\d\d):(\d\d),(\d{3})/g, (_, h, m, sec, ms) => {
  const t = h * 3600 + m * 60 + Number(sec) + ms / 1000;
  const real = Math.round((t + gaps.filter(([pos]) => pos < t).reduce((a, [, s]) => a + s, 0)) * 1000);
  return new Date(real).toISOString().slice(11, 23).replace('.', ',');
}));
rmSync(flat);
rmSync(tsv);

const source = join(PIECE, 'plan.json');
const plan = join(dirname(OUT), 'plan.json'); // el inglés sale de una copia del español, con sus tiempos
let n = 0;
writeFileSync(plan, readFileSync(source, 'utf8').replace(/"from": [\d.]+, "to": [\d.]+/g, () => { n++; return `"from": ${cuts[`s${n}`]}, "to": ${n < 9 ? cuts[`s${n + 1}`] : end}`; }));
console.log(`${lang}: silencios metidos (escena@segundo de la frase +s): ${holds.map((h) => `${h.i + 1}@${round(h.pos)}+${h.s}`).join(' ')}`);
console.log(`${lang}: pantalla, s con el texto completo / s que pide: ${screens.map((x) => `${x[0]} ${x[1]}/${x[2]}`).join(' · ')}`);
console.log(`${lang}: ${end} s; sin voz: ${wavs.map((f, i) => (existsSync(f) ? '' : `0${i + 1}`)).filter(Boolean).join(', ') || 'ninguna'}`);
}
for (const [lang, estimada] of Object.entries(LANGS)) montar(lang, estimada);
