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
const AIRE = [0.4, 0.4, 0.2, 0.4, 0.4, 0.6, 0.4, 0.2, 1.2]; // lo que cada escena dura de más sobre su frase
const ANTES = 0.2; // la voz entra esto después del corte
// Ritmo de lectura (pedido de la persona): cada pantalla dura al menos LEE por palabra de lo que hay en ella, más REPOSO.
const LEE = 0.35;
const REPOSO = 1.5;
// Los textos en pantalla, tal cual están en index.html: de ahí salen las palabras de cada pantalla.
const T = new Function(`return ${/const T=(\{[\s\S]*?\n\}\});\n/.exec(readFileSync(join(VIDEO, 'index.html'), 'utf8'))[1]}`)();
const need = (...texts) => LEE * texts.flat(3).join(' ').split(/\s+/).filter(Boolean).length + REPOSO;
const round = (x) => Math.round(x * 100) / 100;
const run = (p, a) => execFileSync(p, a, { encoding: 'utf8' });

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
const len0 = dur.map((d, i) => d + AIRE[i]);
const said = (n, f) => ANTES + f * dur[n - 1]; // fracción de la frase, desde el inicio de su escena
const part = (n, f) => f * len0[n - 1]; // fracción de la escena sin alargar
// Las pantallas de cada escena: [marca con la que entra, segundo preferido (con la voz), lo mínimo que dura].
const S = [
  [['', 0, need(L.s1.a, L.s1.cut)], ['s1b', said(1, 0.63), need(L.s1.b, L.s1.q)]],
  [['', 0, need(L.s2.name, L.s2.root, L.s2.items)]],
  [['', 0, need(L.s3.title, L.s3.term, L.s3.clone)], ['s3b', part(3, 0.34), need(L.s3.agent, L.s3.ask)], ['s3c', part(3, 0.62), need(L.s3.does, L.s3.found)]],
  [['', 0, need(L.s4.title, L.s4.file, L.s4.code)], ['s4b', said(4, 0.44), need(L.s4.term, L.s4.bad)], ['s4c', said(4, 0.83), need(L.s4.term, L.s4.good, L.s4.goodNote)]],
  [['', 0, need(L.s5.title, L.s5.term, L.s5.rows)]],
  [['', 0, need(L.s6.title, L.s6.log, L.s6.logrows)], ['s6clear', part(6, 0.3), 3.2], ['s6empty', part(6, 0.46), 1.2], ['s6back', part(6, 0.6), need(L.s6.chat, L.s6.back)]],
  [['', 0, need(L.s7.fixTitle, L.s7.file, L.s7.code)], ['s7b', part(7, 0.35), need(L.s7.term, L.s7.green)], ['s7c', part(7, 0.6), need(L.s7.title, L.s7.term, L.s7.main)]],
  [['', 0, need(L.s8.title, L.s8.cmd, L.s8.note)], ['s8b', part(8, 0.47), need(L.s8.title, L.s8.cmd, L.s8.note, L.s8.auto, L.s8.other)]],
  [['', 0, need(L.s9.name, L.s9.url, L.s9.lic)]],
];
const sum = (list) => list.reduce((a, p) => a + p[2], 0);
const start = [0];
const inner = {};
S.forEach((parts, i) => {
  const len = Math.max(len0[i], sum(parts));
  let at = 0;
  parts.slice(1).forEach(([mark, want], k) => {
    at = Math.min(Math.max(want, at + parts[k][2]), len - sum(parts.slice(k + 1)));
    inner[mark] = round(start[i] + at);
  });
  start.push(start[i] + len);
});
const end = Math.ceil(start[9]);
start[9] = end;

const cuts = {};
dur.forEach((d, i) => { cuts[`s${i + 1}`] = round(start[i]); cuts[`v${i + 1}`] = round(start[i] + ANTES); cuts[`d${i + 1}`] = round(d); });
Object.assign(cuts, inner, { end, ...(lang === 'es' ? {} : { lang }) });
writeFileSync(join(OUT, 'cuts.js'), `// Generado por montar.mjs a partir de la voz: no editar a mano.\nglobalThis.CUTS = ${JSON.stringify(cuts, null, 2)};\n`);

const have = wavs.map((f, i) => [f, i]).filter(([f]) => existsSync(f));
const out = join(OUT, 'voice.wav');
run('ffmpeg', ['-v', 'error', '-y', ...have.flatMap(([f]) => ['-i', f]), '-filter_complex',
  `${have.map(([, i], n) => `[${n}:a]aresample=24000,adelay=${Math.round((start[i] + ANTES) * 1000)}:all=1[a${n}]`).join(';')};${have.map((_, n) => `[a${n}]`).join('')}amix=inputs=${have.length}:normalize=0,apad=whole_dur=${end}[a]`,
  '-map', '[a]', '-t', String(end), '-ac', '1', '-c:a', 'pcm_s16le', '-bitexact', out]);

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
  return `${i + 1}\t${round(start[i] + ANTES + a)}\t${round(start[i] + ANTES + b)}`;
}).join('\n')}\n`);
process.stdout.write(run('python3', [join(ROOT, 'scripts/subtitulos.py'), join(VIDEO, `guion-${lang}.txt`), tsv, out, join(PIECE, `media/subtitulos-${lang}.srt`), '--rehacer']));
rmSync(tsv);

const source = join(PIECE, 'plan.json');
const plan = join(dirname(OUT), 'plan.json'); // el inglés sale de una copia del español, con sus tiempos
let n = 0;
writeFileSync(plan, readFileSync(source, 'utf8').replace(/"from": [\d.]+, "to": [\d.]+/g, () => { n++; return `"from": ${cuts[`s${n}`]}, "to": ${n < 9 ? cuts[`s${n + 1}`] : end}`; }));
console.log(`${lang}: ${end} s; sin voz: ${wavs.map((f, i) => (existsSync(f) ? '' : `0${i + 1}`)).filter(Boolean).join(', ') || 'ninguna'}`);
}
for (const [lang, estimada] of Object.entries(LANGS)) montar(lang, estimada);
