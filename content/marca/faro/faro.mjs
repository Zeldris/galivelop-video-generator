#!/usr/bin/env node
// Pone la entrada y el cierre del faro delante y detrás de un vídeo ya hecho (GVV-29), sin mover sus tiempos.
//   GW_PLAYWRIGHT_DIR=../galivelop node faro.mjs <pieza> <salida.mp4> <#color del proyecto> <es|en> [subtítulos.srt]
// Usa solo <pieza>/media/video.mp4 (imagen y sonido). El conjunto se nivela y se comprueba con sound.mjs: -14 LUFS.
import { execFileSync } from 'node:child_process';
import { constants, copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { measure, mount, probe } from '../../../.claude/skills/gw-media-video/scripts/sound.mjs';

const FPS = 30;
const RATE = 48000;
const [WIDTH, HEIGHT] = [1920, 1080]; // el diseño aprobado es de este tamaño y no se dibuja otro
const [OPEN, CLOSE] = [96, 180]; // fotogramas de la entrada y del cierre
const [PIECE, ENTRY, EXIT] = [-14, -18, -20]; // LUFS de cada sonido antes de nivelar el conjunto
const HERE = dirname(fileURLToPath(import.meta.url));

const [, , folder, target, color, lang, subtitles, ...rest] = process.argv;
if (!folder || !/\.mp4$/i.test(target ?? '') || !/^#[0-9a-f]{6}$/i.test(color ?? '') || !['es', 'en'].includes(lang) || rest.length) {
  throw new Error('uso: node faro.mjs <pieza> <salida.mp4> <#rrggbb> <es|en> [subtitulos.srt]');
}
const srtOut = target.replace(/\.mp4$/i, '.srt');
if (existsSync(target)) throw new Error(`${target} ya existe; usa otro nombre`);
const into = dirname(resolve(target));
if (!statSync(into, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`la carpeta de salida no existe: ${into}`);
if (subtitles !== undefined) {
  if (!statSync(subtitles, { throwIfNoEntry: false })?.isFile()) throw new Error(`no existen los subtítulos: ${subtitles}`);
  if (existsSync(srtOut)) throw new Error(`${srtOut} ya existe; usa otro nombre de salida`);
}
const video = join(resolve(folder), 'media', 'video.mp4');
if (!existsSync(video)) throw new Error(`la pieza no tiene media/video.mp4: ${video}`);
const streams = (entries, ...args) => JSON.parse(probe(...args, '-show_entries', `stream=${entries}`, '-of', 'json', video)).streams;
const [image = {}] = streams('width,height,r_frame_rate,nb_read_packets,color_space,color_range,color_primaries,color_transfer', '-select_streams', 'v:0', '-count_packets');
const size = `${image.width}x${image.height}`;
if (size !== `${WIDTH}x${HEIGHT}`) throw new Error(`${video} mide ${size} y el faro solo se dibuja sobre ${WIDTH}x${HEIGHT}`);
if (image.r_frame_rate !== `${FPS}/1`) throw new Error(`${video} va a ${image.r_frame_rate} imágenes por segundo y tiene que ir a ${FPS}`);
// Sin etiquetas, la pieza se toma por bt709 de rango tv, como las de la skill. Otra etiqueta se rechaza: declararla bt709 cambiaría sus colores.
const foreign = Object.entries({ color_space: 'bt709', color_range: 'tv', color_primaries: 'bt709', color_transfer: 'bt709' })
  .filter(([key, value]) => ![undefined, 'unknown', value].includes(image[key]));
if (foreign.length) {
  throw new Error(`${video} está etiquetado en otro color (${foreign.map(([key]) => `${key} ${image[key]}`).join(', ')}) y el faro solo monta vídeos bt709 de rango tv: conviértelo antes`);
}
const frames = Number.parseInt(image.nb_read_packets, 10);
if (!(frames >= 2)) throw new Error(`${video}: no se pudieron contar sus fotogramas o es demasiado corto (hacen falta 2)`);
if (!streams('index', '-select_streams', 'a').length) throw new Error(`${video} no tiene sonido`);
const total = OPEN + frames + CLOSE;
const heard = measure(video, [], ['-t', String(frames / FPS)]).loud;
if (!(heard > -70)) throw new Error(`el sonido de ${video} está en silencio`);
function playwright() {
  for (const d of [process.env.GW_PLAYWRIGHT_DIR, process.cwd()].filter(Boolean)) {
    try { return createRequire(join(resolve(d), 'x.js'))('playwright'); } catch { /* la siguiente */ }
  }
  throw new Error('no se encuentra Playwright; pon en GW_PLAYWRIGHT_DIR una carpeta que lo tenga');
}
const { chromium } = playwright();
const ffmpeg = (...args) => execFileSync('ffmpeg', ['-n', '-loglevel', 'error', ...args], { stdio: 'inherit' });
const work = mkdtempSync(join(tmpdir(), 'faro-'));
try {
  // Antes del trabajo largo: unos subtítulos que no se leen se rechazan ya.
  const shifted = join(work, 'subtitulos.srt');
  if (subtitles !== undefined) {
    ffmpeg('-itsoffset', String(OPEN / FPS), '-i', resolve(subtitles), '-c:s', 'srt', shifted);
    if (!readFileSync(shifted, 'utf8').includes('-->')) throw new Error(`${subtitles} no tiene ningún subtítulo`);
  }

  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT } });
    await page.goto(pathToFileURL(join(HERE, 'faro.html')).href);
    await page.evaluate(async ([c, l]) => {
      window.setup(c, l);
      await Promise.all([...document.fonts].map((f) => f.load()));
      await Promise.all([...document.images].map((i) => i.decode()));
    }, [color, lang]);
    for (let i = 0; i < OPEN + CLOSE; i++) {
      await page.evaluate((t) => window.draw(t), i / FPS);
      const name = i < OPEN ? `a${String(i).padStart(3, '0')}` : `b${String(i - OPEN).padStart(3, '0')}`;
      writeFileSync(join(work, `${name}.png`), await page.screenshot({ omitBackground: true }));
    }
  } finally { await browser.close(); }

  // El navegador guarda sin alfa las capturas opacas, y un cambio de formato a media secuencia recorta el montaje sin avisar:
  // cada capa se pasa antes a un solo formato.
  const [opening, closing] = ['a', 'b'].map((name) => {
    const file = join(work, `${name}.mov`);
    ffmpeg('-framerate', String(FPS), '-i', join(work, `${name}%03d.png`), '-c:v', 'qtrle', '-pix_fmt', 'argb', file);
    return file;
  });

  // El fotograma 0 del vídeo es su portada: se cambia por el 1, para que la ola no destape un destello.
  // Matriz y rango se dicen en cada entrada: sin ellos, ffmpeg convierte por su cuenta y el color de las capas cambia.
  const bt709 = 'setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709';
  const piece = `${bt709},scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p`;
  const layer = `scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuva420p,${bt709}`;
  const F = `[0:v]${piece},trim=start_frame=1,setpts=PTS-STARTPTS,tpad=start=${OPEN + 1}:start_mode=clone:stop=${CLOSE}:stop_mode=clone[v];`
    + `[1:v]${layer}[a];[2:v]${layer},setpts=PTS+${OPEN + frames}/${FPS}/TB[b];`
    + '[v][a]overlay=eof_action=pass[x];[x][b]overlay=eof_action=pass,format=yuv420p[o]';
  const picture = join(work, 'imagen.mp4');
  ffmpeg('-i', video, '-i', opening, '-i', closing,
    '-filter_complex', F, '-map', '[o]', '-an', '-frames:v', String(total),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '4',
    picture);

  // Cada sonido con una ganancia fija: el de la pieza, recortado a su imagen, entre la entrada y el cierre.
  const sounds = [join(HERE, 'sonido', 'entrada.flac'), join(HERE, 'sonido', 'cierre.flac')];
  const [entryGain, exitGain] = [ENTRY, EXIT].map((level, i) => level - measure(sounds[i]).loud);
  const same = `aresample=${RATE},aformat=sample_fmts=fltp:channel_layouts=stereo`;
  const perFrame = RATE / FPS;
  const mix = join(work, 'mezcla.wav');
  ffmpeg('-i', video, '-i', sounds[0], '-i', sounds[1], '-filter_complex',
    `[0:a:0]${same},atrim=end_sample=${frames * perFrame},volume=${(PIECE - heard).toFixed(2)}dB:precision=float,adelay=${OPEN * perFrame}S:all=1[p];`
    + `[1:a:0]${same},volume=${entryGain.toFixed(2)}dB:precision=float[e];`
    + `[2:a:0]${same},volume=${exitGain.toFixed(2)}dB:precision=float,adelay=${(OPEN + frames) * perFrame}S:all=1[c];`
    + `[p][e][c]amix=inputs=3:duration=longest:normalize=0,apad=whole_dur=${total / FPS}[a]`,
    '-map', '[a]', '-t', String(total / FPS), '-c:a', 'pcm_f32le', mix);
  const out = join(work, 'salida.mp4');
  mount({ music: { file: mix, gain: 0 }, duration: total / FPS }, picture, out, work);
  const made = Number.parseInt(probe('-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out), 10);
  if (made !== total) throw new Error(`el montaje tiene ${made} fotogramas y tenían que ser ${total}: no se guarda ${target}`);
  // Copiar y no renombrar: la carpeta temporal puede estar en otro sistema de archivos. COPYFILE_EXCL no pisa nada.
  copyFileSync(out, target, constants.COPYFILE_EXCL);
  if (subtitles !== undefined) copyFileSync(shifted, srtOut, constants.COPYFILE_EXCL);
} finally { rmSync(work, { recursive: true, force: true }); }
console.log(`${target}: ${total} fotogramas, ${(total / FPS).toFixed(2)} s; el cierre entra en ${((OPEN + frames) / FPS).toFixed(2)} s`);
