#!/usr/bin/env node
// Pone la entrada y el cierre del faro delante y detrás de un vídeo ya hecho (GVV-29), sin mover sus tiempos.
//   GW_PLAYWRIGHT_DIR=../galivelop node faro.mjs [--3d] <pieza> <salida.mp4> <#color del proyecto> <es|en> [subtítulos.srt]
// Con --3d (GVV-36), la pareja en 3D: las capas de galivelop-anime-generator, ver faro3d.mjs.
// Usa solo <pieza>/media/video.mp4 (imagen y sonido). El conjunto se nivela y se comprueba con sound.mjs: -14 LUFS.
import { execFileSync } from 'node:child_process';
import { constants, copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { BLACK, SOUND_DELAY, compose, findLayers, textShots } from './faro3d.mjs';
import { measure, mount, probe } from '../../../.claude/skills/gw-media-video/scripts/sound.mjs';

const FPS = 30;
const RATE = 48000;
const [WIDTH, HEIGHT] = [1920, 1080]; // el diseño aprobado es de este tamaño y no se dibuja otro
const [PIECE, ENTRY, EXIT] = [-14, -18, -20]; // LUFS de cada sonido antes de nivelar el conjunto
const HERE = dirname(fileURLToPath(import.meta.url));

const args = process.argv.slice(2);
const threeD = args[0] === '--3d';
if (threeD) args.shift();
const [folder, target, color, lang, subtitles, ...rest] = args;
const [OPEN, CLOSE] = [threeD ? 150 : 96, 180]; // fotogramas de la entrada y del cierre
if (!folder || !/\.mp4$/i.test(target ?? '') || !/^#[0-9a-f]{6}$/i.test(color ?? '') || !['es', 'en'].includes(lang) || rest.length) {
  throw new Error('uso: node faro.mjs [--3d] <pieza> <salida.mp4> <#rrggbb> <es|en> [subtitulos.srt]');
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
// Un archivo estropeado se dice en español, no con el mensaje de ffmpeg; que falte ffmpeg no es culpa del archivo.
const read = (file, work) => {
  try { return work(); } catch (cause) {
    const missing = /^(\w+) not found; install ffmpeg$/.exec(cause.message);
    throw new Error(missing ? `falta ${missing[1]}: instala ffmpeg` : `no se puede leer ${file}: está estropeado o no es un vídeo`, { cause });
  }
};
const streams = (entries, ...args) => read(video, () => JSON.parse(probe(...args, '-show_entries', `stream=${entries}`, '-of', 'json', video)).streams);
const [image = {}] = streams('width,height,r_frame_rate,start_time,nb_read_packets,color_space,color_range,color_primaries,color_transfer'
  + ':stream_side_data=rotation:stream_tags=rotate', '-select_streams', 'v:0', '-count_packets');
// Un giro apuntado en los metadatos cambia el tamaño con el que se ve: 1920x1080 girado sale a 1080x1920.
const turn = image.side_data_list?.find((d) => d.rotation)?.rotation ?? Number(image.tags?.rotate ?? 0);
if (turn) throw new Error(`${video} tiene un giro de ${turn}° en sus metadatos: gíralo de verdad antes`);
const size = `${image.width}x${image.height}`;
if (size !== `${WIDTH}x${HEIGHT}`) throw new Error(`${video} mide ${size} y el faro solo se dibuja sobre ${WIDTH}x${HEIGHT}`);
if (image.r_frame_rate !== `${FPS}/1`) throw new Error(`${video} va a ${image.r_frame_rate} imágenes por segundo y tiene que ir a ${FPS}`);
if (Math.abs(Number(image.start_time ?? 0)) > 0.001) throw new Error(`la imagen de ${video} no empieza en el segundo 0, sino en el ${Number(image.start_time)}: corrígelo antes`);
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
const heard = read(video, () => measure(video, [], ['-t', String(frames / FPS)])).loud;
if (!(heard > -70)) throw new Error(`el sonido de ${video} está en silencio`);
function playwright() {
  for (const d of [process.env.GW_PLAYWRIGHT_DIR, process.cwd()].filter(Boolean)) {
    try { return createRequire(join(resolve(d), 'x.js'))('playwright'); } catch { /* la siguiente */ }
  }
  throw new Error('no se encuentra Playwright; pon en GW_PLAYWRIGHT_DIR una carpeta que lo tenga');
}
const { chromium } = playwright();
const layers = threeD ? findLayers() : null;
const ffmpeg = (...args) => execFileSync('ffmpeg', ['-nostdin', '-n', '-loglevel', 'error', ...args], { stdio: 'inherit' });
const work = mkdtempSync(join(tmpdir(), 'faro-'));
try {
  // Antes del trabajo largo: unos subtítulos que no se leen, o que se perderían, se rechazan ya.
  const shifted = join(work, 'subtitulos.srt');
  if (subtitles !== undefined) {
    const unreadable = `no se pueden leer los subtítulos ${subtitles}`;
    let bytes;
    try { bytes = readFileSync(subtitles); } catch { throw new Error(unreadable); }
    let text;
    // ffmpeg se salta en silencio las líneas que no son UTF-8.
    try { text = new TextDecoder('utf-8', { fatal: true }).decode(bytes); } catch { throw new Error(`${subtitles} no está en UTF-8: guárdalo en UTF-8`); }
    // ffmpeg solo lee los tiempos completos; una línea parecida la deja como texto del subtítulo anterior, sin avisar.
    const time = String.raw`\d+:\d{1,2}:\d{1,2}[,.]\d+`;
    const exact = new RegExp(`^[ \\t]*${time}[ \\t]*-->[ \\t]*${time}`);
    const like = text.match(/^[ \t]*\d+(?:(?:[:.,]\d+)+[ \t]*--+|:\d+(?:[:.,]\d+)+[ \t]*[-–—]+)[ \t]*>.*/gm) ?? [];
    const wrong = like.find((line) => !exact.test(line));
    if (wrong) throw new Error(`${subtitles} tiene mal escritos los tiempos «${wrong.trim()}»: tienen que ser como 00:00:01,000 --> 00:00:02,000`);
    const cues = (srt) => (srt.match(new RegExp(exact.source, 'gm')) ?? []).length;
    if (!cues(text)) throw new Error(`${subtitles} no tiene ningún subtítulo`);
    try { execFileSync('ffmpeg', ['-nostdin', '-n', '-loglevel', 'error', '-itsoffset', String(OPEN / FPS), '-i', resolve(subtitles), '-c:s', 'srt', shifted], { stdio: 'pipe' }); }
    catch { throw new Error(unreadable); }
    const kept = cues(readFileSync(shifted, 'utf8'));
    if (kept !== cues(text)) throw new Error(`${subtitles} tiene ${cues(text)} subtítulos y solo se leen ${kept}: revisa los que estén vacíos o mal escritos`);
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
    if (layers) await textShots(page, color, lang, [join(work, 'a.png'), join(work, 'b.png')]);
    // `optimizeForSpeed` comprime menos el PNG, sin perder nada, y tarda la mitad (GVV-44).
    // El fondo transparente se pone y se quita en cada captura, como hace Playwright: así se repinta la página entera. Puesto una
    // sola vez, Chromium repinta solo lo que cambia y 50 de los 276 fotogramas salen con algún píxel distinto.
    const cdp = await page.context().newCDPSession(page);
    for (let i = 0; !layers && i < OPEN + CLOSE; i++) {
      await page.evaluate((t) => window.draw(t), i / FPS);
      const name = i < OPEN ? `a${String(i).padStart(3, '0')}` : `b${String(i - OPEN).padStart(3, '0')}`;
      await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
      await cdp.send('Emulation.setDefaultBackgroundColorOverride', {});
      writeFileSync(join(work, `${name}.png`), Buffer.from(data, 'base64'));
    }
  } finally { await browser.close(); }

  // El navegador guarda sin alfa las capturas opacas, y un cambio de formato a media secuencia recorta el montaje sin avisar:
  // cada capa se pasa antes a un solo formato.
  const [opening, closing] = ['a', 'b'].map((name, i) => {
    const file = join(work, `${name}.mov`);
    if (layers) compose(layers[i], join(work, `${name}.png`), color, file);
    else ffmpeg('-framerate', String(FPS), '-i', join(work, `${name}%03d.png`), '-c:v', 'qtrle', '-pix_fmt', 'argb', file);
    return file;
  });

  // El fotograma 0 del vídeo es su portada: se cambia por el 1, para que la ola no destape un destello.
  // Matriz y rango se dicen en cada entrada: sin ellos, ffmpeg convierte por su cuenta y el color de las capas cambia.
  const bt709 = 'setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709';
  const piece = `${bt709},scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p`;
  const layer = `scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuva420p,${bt709}`;
  const blackOut = threeD ? `fade=t=out:start_frame=${OPEN + frames + BLACK[0]}:nb_frames=${BLACK[1]},` : '';
  const F = `[0:v]${piece},trim=start_frame=1,setpts=PTS-STARTPTS,tpad=start=${OPEN + 1}:start_mode=clone:stop=${CLOSE}:stop_mode=clone[v];`
    + `[1:v]${layer}[a];[2:v]${layer},setpts=PTS+${OPEN + frames}/${FPS}/TB[b];`
    + `[v][a]overlay=eof_action=pass[x];[x][b]overlay=eof_action=pass,${blackOut}format=yuv420p[o]`;
  const picture = join(work, 'imagen.mp4');
  ffmpeg('-i', video, '-i', opening, '-i', closing,
    '-filter_complex', F, '-map', '[o]', '-an', '-frames:v', String(total),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '4',
    picture);

  // Cada sonido con una ganancia fija: el de la pieza, recortado a su imagen, entre la entrada y el cierre.
  // first_pts=0: si su sonido empieza más tarde que la imagen, el hueco se rellena y suena cuando sonaba.
  // En 3D la entrada dura 5 s: con un sonido hecho a su medida (entrada-5.flac) va desde el principio; si no, el de siempre, retrasado.
  const long = join(HERE, 'sonido', 'entrada-5.flac');
  const own = threeD && existsSync(long);
  const late = threeD && !own ? `,adelay=${Math.round(SOUND_DELAY * RATE)}S:all=1` : '';
  const sounds = [own ? long : join(HERE, 'sonido', 'entrada.flac'), join(HERE, 'sonido', 'cierre.flac')];
  const [entryGain, exitGain] = [ENTRY, EXIT].map((level, i) => level - measure(sounds[i]).loud);
  const same = `aresample=${RATE},aformat=sample_fmts=fltp:channel_layouts=stereo`;
  const perFrame = RATE / FPS;
  const mix = join(work, 'mezcla.wav');
  ffmpeg('-i', video, '-i', sounds[0], '-i', sounds[1], '-filter_complex',
    `[0:a:0]aresample=${RATE}:async=1:first_pts=0,${same},atrim=end_sample=${frames * perFrame},volume=${(PIECE - heard).toFixed(2)}dB:precision=float,adelay=${OPEN * perFrame}S:all=1[p];`
    + `[1:a:0]${same},volume=${entryGain.toFixed(2)}dB:precision=float${late}[e];`
    + `[2:a:0]${same},volume=${exitGain.toFixed(2)}dB:precision=float,adelay=${(OPEN + frames) * perFrame}S:all=1[c];`
    + `[p][e][c]amix=inputs=3:duration=longest:normalize=0,apad=whole_dur=${total / FPS}[a]`,
    '-map', '[a]', '-t', String(total / FPS), '-c:a', 'pcm_f32le', mix);
  const out = join(work, 'salida.mp4');
  mount({ music: { file: mix, gain: 0 }, duration: total / FPS }, picture, out, work);
  const [made = {}] = JSON.parse(probe('-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=width,height,nb_read_packets', '-of', 'json', out)).streams;
  if (Number(made.nb_read_packets) !== total || made.width !== WIDTH || made.height !== HEIGHT) {
    throw new Error(`el montaje tiene ${made.nb_read_packets} fotogramas de ${made.width}x${made.height} y tenían que ser ${total} de ${WIDTH}x${HEIGHT}: no se guarda ${target}`);
  }
  // Copiar y no renombrar: la carpeta temporal puede estar en otro sistema de archivos. COPYFILE_EXCL no pisa nada.
  copyFileSync(out, target, constants.COPYFILE_EXCL);
  if (subtitles !== undefined) {
    try { copyFileSync(shifted, srtOut, constants.COPYFILE_EXCL); } catch {
      rmSync(target);
      throw new Error(`no se pudieron guardar los subtítulos en ${srtOut}: tampoco se guarda ${target}`);
    }
  }
} finally { rmSync(work, { recursive: true, force: true }); }
for (const { dir } of layers ?? []) console.log(`capas: ${dir}`);
console.log(`${target}: ${total} fotogramas, ${(total / FPS).toFixed(2)} s; el cierre entra en ${((OPEN + frames) / FPS).toFixed(2)} s`);
