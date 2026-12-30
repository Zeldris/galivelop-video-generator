#!/usr/bin/env node
// La entrada del faro en 3D en vertical (1080x1920) o en cuadrado (1080x1080), sola y con su sonido (P-38g8ff).
//   GW_PLAYWRIGHT_DIR=../galivelop node entrada-formato.mjs <vertical|cuadrado> <salida.mp4> <#color del proyecto>
// Donde la ola destapa la pieza queda negro: montarla delante de un vídeo espera a que haya cierre de esos formatos.
import { execFileSync } from 'node:child_process';
import { constants, copyFileSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { FORMATOS, SOUND_DELAY, compose, findLayers, formatShot } from './faro3d.mjs';
import { mount } from '../../../.claude/skills/gw-media-video/scripts/sound.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const [format, target, color, ...rest] = process.argv.slice(2);
if (!Object.hasOwn(FORMATOS, format ?? '') || !/\.mp4$/i.test(target ?? '') || !/^#[0-9a-f]{6}$/i.test(color ?? '') || rest.length) {
  throw new Error('uso: node entrada-formato.mjs <vertical|cuadrado> <salida.mp4> <#rrggbb>');
}
if (existsSync(target)) throw new Error(`${target} ya existe; usa otro nombre`);
const [part] = findLayers([FORMATOS[format]]);
const { chromium } = createRequire(join(resolve(process.env.GW_PLAYWRIGHT_DIR ?? '.'), 'x.js'))('playwright');
const ffmpeg = (...args) => execFileSync('ffmpeg', ['-nostdin', '-n', '-loglevel', 'error', ...args], { stdio: 'inherit' });
const work = mkdtempSync(join(tmpdir(), 'faro-'));
try {
  const text = join(work, 'texto.png');
  const browser = await chromium.launch();
  let box;
  try {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(join(HERE, 'faro.html')).href);
    await page.evaluate(async () => {
      await Promise.all([...document.fonts].map((f) => f.load()));
      await Promise.all([...document.images].map((i) => i.decode()));
    });
    box = await formatShot(page, part, color, text);
  } finally { await browser.close(); }
  const scene = join(work, 'entrada.mov');
  compose({ ...part, box }, text, color, scene);
  const picture = join(work, 'imagen.mp4');
  const seconds = part.frames / 30;
  ffmpeg('-f', 'lavfi', '-i', `color=black:s=${part.size.join('x')}:r=30,format=gbrp`, '-i', scene, '-filter_complex',
    '[0:v][1:v]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o]', '-map', '[o]', '-frames:v', String(part.frames),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-threads', '4', picture);
  const long = join(HERE, 'sonido', 'entrada-5.flac');
  const own = existsSync(long);
  const sound = join(work, 'sonido.wav');
  ffmpeg('-i', own ? long : join(HERE, 'sonido', 'entrada.flac'), '-af',
    `aresample=48000${own ? '' : `,adelay=${Math.round(SOUND_DELAY * 48000)}S:all=1`},apad=whole_dur=${seconds}`, '-t', String(seconds), '-c:a', 'pcm_f32le', sound);
  const out = join(work, 'salida.mp4');
  mount({ music: { file: sound, gain: 0 }, duration: seconds }, picture, out, work);
  copyFileSync(out, target, constants.COPYFILE_EXCL);
} finally { rmSync(work, { recursive: true, force: true }); }
console.log(`capas: ${part.dir}\n${target}: ${part.frames} fotogramas de ${part.size.join('x')}`);
