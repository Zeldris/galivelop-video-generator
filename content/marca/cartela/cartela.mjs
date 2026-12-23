#!/usr/bin/env node
// Pone la cartela fija de Galivelop al principio y al final de un vídeo ya hecho, como una capa encima de él.
//   GW_PLAYWRIGHT_DIR=../galivelop node cartela.mjs <pieza> <salida.mp4> <#color del proyecto> ["línea del cierre"]
// Usa <pieza>/media/video.mp4 y su video/score.mjs: la música es la del vídeo, alargada bajo las dos cartelas.
// El sonido se nivela y se comprueba como en los vídeos de la skill (sound.mjs): -14 LUFS.
import { execFileSync } from 'node:child_process';
import { constants, copyFileSync, existsSync, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { mount } from '../../../.claude/skills/gw-media-video/scripts/sound.mjs';
import { track, wav } from '../../../.claude/skills/gw-media-video/scripts/synth.mjs';

const FPS = 30;
const [WIDTH, HEIGHT] = [1920, 1080]; // el diseño aprobado es de este tamaño y no se dibuja otro
const [HOLD, WIPE, END] = [33, 18, 48]; // fotogramas: cartela quieta, transición, cartela final quieta
const HERE = dirname(fileURLToPath(import.meta.url));
const [, , folder, target, color, line = ''] = process.argv;
if (!folder || !target || !/^#[0-9a-f]{6}$/i.test(color ?? '')) throw new Error('uso: node cartela.mjs <pieza> <salida.mp4> <#rrggbb> ["línea"]');
if (existsSync(target)) throw new Error(`${target} ya existe; usa otro nombre`);
const into = dirname(resolve(target));
if (!statSync(into, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`la carpeta de salida no existe: ${into}`);
const has = (name) => ['wav', 'flac', 'ogg', 'mp3'].some((x) => existsSync(join(resolve(folder), 'video', `${name}.${x}`)));
if (has('voice')) throw new Error('la pieza tiene voz y aquí se perdería: falta montarla');
if (has('music')) throw new Error('la pieza tiene música grabada (video/music.*) y aquí se perdería: falta montarla');
if (!existsSync(join(resolve(folder), 'video', 'score.mjs'))) throw new Error('la pieza no tiene video/score.mjs, la partitura que la cartela alarga: no se puede montar');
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

  // La música entera se desplaza lo que dura la cartela. Un pad en el segundo 0 se alarga para sonar ya debajo de ella;
  // si la partitura no lo trae, la cartela inicial queda muda.
  const lead = HOLD / FPS;
  const score = track(total / FPS);
  const shifted = new Proxy(score, { get: (s, k) => (typeof s[k] !== 'function' || k === 'room' || k === 'fade' ? s[k]
    : k === 'pad' ? (at, m, len, ...r) => (at <= 0 ? s.pad(0, m, len + lead, ...r) : s.pad(at + lead, m, len, ...r))
      : (at, ...r) => s[k](at + lead, ...r)) });
  (await import(pathToFileURL(join(resolve(folder), 'video', 'score.mjs')).href)).default(shifted, total / FPS - lead);
  writeFileSync(join(work, 'score.wav'), wav(score));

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
  mount({ music: { file: join(work, 'score.wav'), gain: 0 }, duration: total / FPS }, picture, mounted, work);
  if (mounted !== out) execFileSync('ffmpeg', ['-n', '-loglevel', 'error', '-i', mounted, '-map', '0', '-c', 'copy', out], { stdio: 'inherit' });
  // Copiar y no renombrar: la carpeta temporal puede estar en otro sistema de archivos. COPYFILE_EXCL no pisa nada.
  copyFileSync(out, target, constants.COPYFILE_EXCL);
} finally { rmSync(work, { recursive: true, force: true }); }
console.log(`${target}: ${total} fotogramas, ${(total / FPS).toFixed(2)} s; la cartela final entra en ${(closeAt / FPS).toFixed(2)} s`);
