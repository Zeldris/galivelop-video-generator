// El faro en 3D (GVV-36): las capas que entrega galivelop-anime-generator, con nuestros textos, para faro.mjs --3d.
// Las capas no entran en git: se leen de <salida>/entregas/faro (la `salida` de ~/.config/galivelop-anime/config.json) o de GVV_FARO_CAPAS.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const FPS = 30;
// Fotogramas de cada tramo y de su ola; desde cuál y con qué umbral el haz descubre el texto, y el fundido que lo completa.
export const TRAMOS = [
  { name: 'entrada', frames: 150, wave: [114, 36], beam: { from: 0, floor: 40, ramp: 40 }, full: [72, 13] },
  { name: 'cierre', frames: 180, wave: [0, 24], beam: { from: 87, floor: 8, ramp: 32 }, full: [105, 12] },
];
export const BLACK = [159, 18]; // el fundido a negro del cierre: desde qué fotograma suyo y en cuántos
export const SOUND_DELAY = 1.4; // entrada.flac dura 3,2 s: así su ola cae en la de las capas, a los 3,8 s

function root() {
  if (process.env.GVV_FARO_CAPAS) return process.env.GVV_FARO_CAPAS;
  const file = join(homedir(), '.config', 'galivelop-anime', 'config.json');
  let out;
  try { out = JSON.parse(readFileSync(file, 'utf8')).salida; } catch { /* se dice abajo */ }
  if (!out) throw new Error(`faltan las capas del faro 3D: no se lee «salida» en ${file}; o pon en GVV_FARO_CAPAS la carpeta que tiene entrada/ y cierre/`);
  return join(out, 'entregas', 'faro');
}

/** Las carpetas de cada tramo, con todos sus fotogramas; si falta algo, se dice antes de abrir el navegador. */
export function findLayers() {
  const base = root();
  return TRAMOS.map((part) => {
    const parent = join(base, part.name);
    const made = (existsSync(parent) ? readdirSync(parent) : []).filter((n) => n.startsWith('estable-'))
      .map((n) => join(parent, n)).sort((a, b) => statSync(b).mtimeMs - statSync(a).mtimeMs);
    if (!made.length) throw new Error(`faltan las capas del faro 3D: no hay ninguna carpeta estable-* en ${parent}`);
    const dir = made[0]; // la más reciente
    const [start, count] = part.wave;
    for (const [layer, first, n] of [['fondo', 0, part.frames], ['haz', 0, part.frames],
      ['ola', start, count], ['ola-mascara', start, count], ['ola-borde', start, count]]) {
      for (let i = first; i < first + n; i++) {
        const file = join(dir, layer, `${String(i).padStart(4, '0')}.png`);
        if (!existsSync(file)) throw new Error(`faltan las capas del faro 3D: no está ${file}`);
      }
    }
    return { ...part, dir };
  });
}

/** El texto de cada tramo, quieto y sobre transparente, con el diseño de faro.html. */
export async function textShots(page, color, lang, files) {
  for (const [i, keep] of ['#n1', '#n2'].entries()) {
    await page.evaluate(([c, l, k]) => {
      window.setup(c, l);
      for (const el of document.querySelectorAll('#video, #in, #out, #borde, #in > *, #out > *')) el.style.display = 'none';
      for (const el of document.querySelectorAll(`${k}, ${k === '#n1' ? '#in' : '#out'}`)) el.style.display = '';
    }, [color, lang, keep]);
    writeFileSync(files[i], await page.screenshot({ omitBackground: true }));
  }
}

/** Un tramo con alfa: fondo, haz y texto, con el hueco del vídeo donde la máscara es blanca, y encima la ola y su borde. */
export function compose({ dir, frames, wave: [start, count], beam, full }, text, color, target) {
  const seq = (layer, first = 0) => ['-framerate', String(FPS), '-start_number', String(first), '-i', join(dir, layer, '%04d.png')];
  const pad = `tpad=start=${start}:stop=${frames - start - count}`;
  // El texto se descubre donde el haz ya ha pasado (lagfun guarda el máximo) y, al final, entero.
  const graph = '[1:v]format=rgba,split[haz][h];'
    + `[h]extractplanes=a,drawbox=t=fill:color=black:enable='lt(n,${beam.from})',lagfun=decay=1,lut=c0='clip((val-${beam.floor})*255/${beam.ramp},0,255)'[swept];`
    + '[2:v]format=rgba,split=3[t][u][w];[u]extractplanes=a[ta];'
    + `[w]fade=t=in:start_frame=${full[0]}:nb_frames=${full[1]}:alpha=1,extractplanes=a[late];`
    + '[ta][swept]blend=all_mode=multiply[lit];[lit][late]blend=all_mode=lighten[alpha];[t][alpha]alphamerge[words];'
    + '[0:v]format=gbrp[back];[back][haz]overlay=format=gbrp[s];[s][words]overlay=format=gbrp,format=gbrap[scene];'
    + `[3:v]format=gbrp,${pad}:color=black,extractplanes=g,lut=c0='255-val'[keep];[scene][keep]alphamerge[canvas];`
    + `[4:v]format=rgba,${pad}:color=black@0[wave];`
    + `[5:v]format=gbrp,${pad}:color=black,extractplanes=g[edge];`
    + `color=c=0x${color.slice(1)}:s=1920x1080:r=${FPS},format=rgba[tint];[tint][edge]alphamerge[rim];`
    + '[canvas][wave]overlay=format=gbrp[c];[c][rim]overlay=format=gbrp,format=argb[o]';
  execFileSync('ffmpeg', ['-nostdin', '-n', '-loglevel', 'error', ...seq('fondo'), ...seq('haz'),
    '-loop', '1', '-framerate', String(FPS), '-i', text, ...seq('ola-mascara', start), ...seq('ola', start), ...seq('ola-borde', start),
    '-filter_complex', graph, '-map', '[o]', '-frames:v', String(frames), '-c:v', 'qtrle', target], { stdio: 'inherit' });
}
