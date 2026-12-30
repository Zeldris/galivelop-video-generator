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
// La entrada en vertical y en cuadrado (P-38g8ff): el nombre queda por encima de la linterna y el haz no puede descubrirlo.
// Lo hace una cortinilla: un borde blando, inclinado como el haz, que baja del fotograma 14 (linterna encendida) al 72 (entero).
// `box`: dónde cabe el nombre [izquierda, arriba, derecha, abajo], dentro de la zona libre que da galivelop-anime-generator.
const WIPE = { from: 14, to: 72, slope: Math.tan(20 * Math.PI / 180), soft: 120 };
export const FORMATOS = {
  vertical: { name: 'entrada-vertical', frames: 150, wave: [114, 36], size: [1080, 1920], box: [90, 330, 990, 890], wipe: WIPE },
  cuadrado: { name: 'entrada-cuadrado', frames: 150, wave: [114, 36], size: [1080, 1080], box: [90, 60, 990, 480], wipe: WIPE },
};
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
export function findLayers(parts = TRAMOS) {
  const base = root();
  return parts.map((part) => {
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

/** El nombre de la entrada, a la medida de la zona de otro formato. Devuelve la caja que ocupa de verdad. */
export async function formatShot(page, { size: [width, height], box }, color, file) {
  await page.setViewportSize({ width, height });
  const used = await page.evaluate(([c, w, h, [left, top, right, bottom]]) => {
    window.setup(c, 'es');
    for (const el of document.querySelectorAll('#video, #out, #borde, #cam1 > :not(#n1)')) el.style.display = 'none';
    for (const el of [document.body, document.getElementById('in'), document.getElementById('cam1')]) Object.assign(el.style, { width: `${w}px`, height: `${h}px` });
    const name = document.getElementById('n1');
    const area = () => {
      const all = [...name.children].map((el) => el.getBoundingClientRect());
      return [Math.min(...all.map((q) => q.left)), Math.min(...all.map((q) => q.top)), Math.max(...all.map((q) => q.right)), Math.max(...all.map((q) => q.bottom))];
    };
    const [x0, y0, x1, y1] = area();
    const scale = Math.min((right - left) / (x1 - x0), (bottom - top) / (y1 - y0));
    const x = (left + right - (x0 + x1) * scale) / 2;
    const y = (top + bottom - (y0 + y1) * scale) / 2;
    Object.assign(name.style, { transformOrigin: '0 0', transform: `translate(${x}px, ${y}px) scale(${scale})` });
    return area();
  }, [color, width, height, box]);
  writeFileSync(file, await page.screenshot({ omitBackground: true }));
  return used;
}

/** La parte descubierta de cada punto (0 a 1) en el fotograma N, para `geq`: 0 en `from` y 1 en `to` en toda la caja del texto. */
export function wipeExpr({ from, to, slope, soft }, [left, top, right, bottom]) {
  const [first, last] = [top - right * slope, bottom - left * slope]; // arriba a la derecha, lo primero; abajo a la izquierda, lo último
  const edge = `${first.toFixed(2)}+${(last - first + soft).toFixed(2)}*clip((N-${from})/${to - from},0,1)`;
  return `clip((${edge}-Y+X*${slope.toFixed(5)})/${soft},0,1)`;
}

/** Un tramo con alfa: fondo, haz y texto, con el hueco del vídeo donde la máscara es blanca, y encima la ola y su borde. */
export function compose({ dir, frames, wave: [start, count], beam, full, size = [1920, 1080], wipe, box }, text, color, target) {
  const seq = (layer, first = 0) => ['-framerate', String(FPS), '-start_number', String(first), '-i', join(dir, layer, '%04d.png')];
  const pad = `tpad=start=${start}:stop=${frames - start - count}`;
  // El texto se descubre donde el haz ya ha pasado (lagfun guarda el máximo) y, al final, entero. Con `wipe`, por la cortinilla.
  const words = wipe
    ? '[1:v]format=rgba[haz];[2:v]format=rgba,split[t][u];'
      + `[u]extractplanes=a,geq=lum='p(X,Y)*${wipeExpr(wipe, box)}'[alpha];[t][alpha]alphamerge[words];`
    : '[1:v]format=rgba,split[haz][h];'
      + `[h]extractplanes=a,drawbox=t=fill:color=black:enable='lt(n,${beam.from})',lagfun=decay=1,lut=c0='clip((val-${beam.floor})*255/${beam.ramp},0,255)'[swept];`
      + '[2:v]format=rgba,split=3[t][u][w];[u]extractplanes=a[ta];'
      + `[w]fade=t=in:start_frame=${full[0]}:nb_frames=${full[1]}:alpha=1,extractplanes=a[late];`
      + '[ta][swept]blend=all_mode=multiply[lit];[lit][late]blend=all_mode=lighten[alpha];[t][alpha]alphamerge[words];';
  const graph = words
    + '[0:v]format=gbrp[back];[back][haz]overlay=format=gbrp[s];[s][words]overlay=format=gbrp,format=gbrap[scene];'
    + `[3:v]format=gbrp,${pad}:color=black,extractplanes=g,lut=c0='255-val'[keep];[scene][keep]alphamerge[canvas];`
    + `[4:v]format=rgba,${pad}:color=black@0[wave];`
    + `[5:v]format=gbrp,${pad}:color=black,extractplanes=g[edge];`
    + `color=c=0x${color.slice(1)}:s=${size.join('x')}:r=${FPS},format=rgba[tint];[tint][edge]alphamerge[rim];`
    + '[canvas][wave]overlay=format=gbrp[c];[c][rim]overlay=format=gbrp,format=argb[o]';
  execFileSync('ffmpeg', ['-nostdin', '-n', '-loglevel', 'error', ...seq('fondo'), ...seq('haz'),
    '-loop', '1', '-framerate', String(FPS), '-i', text, ...seq('ola-mascara', start), ...seq('ola', start), ...seq('ola-borde', start),
    '-filter_complex', graph, '-map', '[o]', '-frames:v', String(frames), '-c:v', 'qtrle', target], { stdio: 'inherit' });
}
