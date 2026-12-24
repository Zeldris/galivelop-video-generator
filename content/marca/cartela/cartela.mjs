#!/usr/bin/env node
// Pone la cartela fija de Galivelop al principio y al final de un vídeo ya hecho, como una capa encima de él.
//   GW_PLAYWRIGHT_DIR=../galivelop node cartela.mjs <pieza> <salida.mp4> <#color del proyecto> ["línea del cierre"] [música]
// Usa <pieza>/media/video.mp4. La música es la del montaje entero, cartelas incluidas, y se pide a su generador; sin ella,
// la pieza tiene que declarar "silent": true en video/sound.json y el resultado no lleva pista de audio.
// El sonido se nivela y se comprueba como en los vídeos de la skill (sound.mjs): -14 LUFS.
import { execFileSync } from 'node:child_process';
import { constants, copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { measure, mount, scoreRejection } from '../../../.claude/skills/gw-media-video/scripts/sound.mjs';

const FPS = 30;
const [WIDTH, HEIGHT] = [1920, 1080]; // el diseño aprobado es de este tamaño y no se dibuja otro
const [HOLD, WIPE, END] = [33, 18, 48]; // fotogramas: cartela quieta, transición, cartela final quieta
const HERE = dirname(fileURLToPath(import.meta.url));
const [, , folder, target, color, line = '', music] = process.argv;
if (!folder || !target || !/^#[0-9a-f]{6}$/i.test(color ?? '')) throw new Error('uso: node cartela.mjs <pieza> <salida.mp4> <#rrggbb> ["línea"] [música]');
if (existsSync(target)) throw new Error(`${target} ya existe; usa otro nombre`);
const into = dirname(resolve(target));
if (!statSync(into, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`la carpeta de salida no existe: ${into}`);
const has = (name) => ['wav', 'flac', 'ogg', 'mp3'].some((x) => existsSync(join(resolve(folder), 'video', `${name}.${x}`)));
if (has('voice')) throw new Error('la pieza tiene voz y aquí se perdería: falta montarla');
const retired = scoreRejection(resolve(folder));
if (retired) throw new Error(retired);
const video = join(resolve(folder), 'media', 'video.mp4');
// En JSON: un vídeo hecho por la skill lleva un perfil ICC y, en CSV, ffprobe añade por él un separador al final.
const probe = (file, entries, ...args) => JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', ...args,
  '-show_entries', `stream=${entries}`, '-of', 'json', file], { encoding: 'utf8' })).streams[0] ?? {};
const count = (file) => Number.parseInt(probe(file, 'nb_read_packets', '-count_packets').nb_read_packets, 10);
const { width, height } = probe(video, 'width,height');
const size = `${width}x${height}`;
if (size !== `${WIDTH}x${HEIGHT}`) throw new Error(`${video} mide ${size} y la cartela solo se dibuja sobre ${WIDTH}x${HEIGHT}`);
const frames = count(video);
if (!(frames > WIPE * 2)) throw new Error(`${video}: no se pudieron contar sus fotogramas o es demasiado corto`);
const closeAt = HOLD + frames - WIPE;
const total = HOLD + frames + END;
// El sonido se decide y se comprueba antes de abrir el navegador.
const needed = `${(total / FPS).toFixed(3)} s`;
function silentPiece() {
  const file = join(resolve(folder), 'video', 'sound.json');
  if (!existsSync(file)) return false;
  try { return JSON.parse(readFileSync(file, 'utf8'))?.silent === true; } catch (e) { throw new Error(`video/sound.json no es JSON válido: ${e.message}`); }
}
function soundPlan() {
  if (!music) {
    if (!has('music') && silentPiece()) return { silent: true, duration: total / FPS };
    const why = has('music') ? 'la pieza tiene música (video/music.*)' : 'la pieza no declara "silent": true en video/sound.json';
    throw new Error(`${why}: pide una música para el montaje entero, de ${needed} exactos, y pásala como quinto argumento`);
  }
  if (silentPiece()) throw new Error('la pieza declara "silent": true en video/sound.json y se le pasa música: quita una de las dos cosas');
  const file = resolve(music);
  let lasts;
  let loud;
  try {
    // Lo que suena de verdad: un archivo cortado a medias sigue declarando en su cabecera la duración entera.
    lasts = execFileSync('ffmpeg', ['-nostdin', '-loglevel', 'error', '-i', file, '-map', '0:a:0', '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
      { maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'pipe'] }).length / 16000;
    ({ loud } = measure(file));
  } catch (e) { throw new Error(`la música ${file} no se puede leer como audio (tiene que durar ${needed}): ${e.message}`); }
  if (!(Math.abs(lasts - total / FPS) <= 0.05)) throw new Error(`la música ${file} dura ${lasts.toFixed(3)} s y tiene que durar ${needed}, lo que el montaje`);
  if (!(loud > -70)) throw new Error(`la música ${file} es silencio: tiene que sonar y durar ${needed}`);
  return { music: { file, gain: 0 }, duration: total / FPS };
}
const sound = soundPlan();
function playwright() {
  for (const d of [process.env.GW_PLAYWRIGHT_DIR, process.cwd()].filter(Boolean)) {
    try { return createRequire(join(resolve(d), 'x.js'))('playwright'); } catch { /* la siguiente */ }
  }
  throw new Error('no se encuentra Playwright; pon en GW_PLAYWRIGHT_DIR una carpeta que lo tenga');
}
const { chromium } = playwright();
const work = mkdtempSync(join(tmpdir(), 'cartela-'));
try {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT } });
    await page.goto(pathToFileURL(join(HERE, 'cartela.html')).href);
    const draw = async (text, mode, u) => {
      await page.evaluate(([c, l, m, v]) => { window.setup(c, l); window.draw(m, v); }, [color, text, mode, u]);
      return page.screenshot({ omitBackground: true });
    };
    await page.evaluate(async () => { await Promise.all([...document.fonts].map((f) => f.load())); await document.images[0].decode(); });
    writeFileSync(join(work, 'a000.png'), await draw('', 'open', 0));
    for (let i = 0; i < WIPE; i++) {
      writeFileSync(join(work, `a${String(1 + i).padStart(3, '0')}.png`), await draw('', 'open', (i + 1) / WIPE));
      writeFileSync(join(work, `b${String(i).padStart(3, '0')}.png`), await draw(line, 'close', (i + 1) / WIPE));
    }
  } finally { await browser.close(); }

  // El fotograma 0 del vídeo es su portada: se cambia por el 1 para que no haya destello bajo la transición.
  const F = `[0:v]trim=start_frame=1,setpts=PTS-STARTPTS,tpad=start=${HOLD + 1}:start_mode=clone:stop=${END}:stop_mode=clone[v];`
    + `[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,tpad=start=${HOLD - 1}:start_mode=clone[a];`
    + `[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,tpad=stop=${END}:stop_mode=clone,setpts=PTS+${closeAt}/${FPS}/TB[b];`
    + '[v][a]overlay=eof_action=pass[x];[x][b]overlay=eof_action=pass,format=yuv420p[o]';
  const picture = join(work, 'imagen.mp4');
  execFileSync('ffmpeg', ['-n', '-loglevel', 'error', '-i', video, '-framerate', String(FPS), '-i', join(work, 'a%03d.png'), '-framerate', String(FPS), '-i', join(work, 'b%03d.png'),
    '-filter_complex', F, '-map', '[o]', '-an', '-t', String(total / FPS),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '4',
    picture], { stdio: 'inherit' });
  const made = count(picture);
  if (made !== total) throw new Error(`el montaje tiene ${made} fotogramas y tenían que ser ${total}: no se guarda ${target}`);
  // El sonido se monta en MP4, donde se puede medir; para otra extensión se copian después las dos pistas.
  const out = join(work, `salida${extname(target)}`);
  const mounted = /^\.(mp4|m4v|mov)$/i.test(extname(target)) ? out : join(work, 'sonado.mp4');
  mount(sound, picture, mounted, work);
  if (mounted !== out) execFileSync('ffmpeg', ['-n', '-loglevel', 'error', '-i', mounted, '-map', '0', '-c', 'copy', out], { stdio: 'inherit' });
  // Copiar y no renombrar: la carpeta temporal puede estar en otro sistema de archivos. COPYFILE_EXCL no pisa nada.
  copyFileSync(out, target, constants.COPYFILE_EXCL);
} finally { rmSync(work, { recursive: true, force: true }); }
console.log(`${target}: ${total} fotogramas, ${(total / FPS).toFixed(2)} s; la cartela final entra en ${(closeAt / FPS).toFixed(2)} s`);
