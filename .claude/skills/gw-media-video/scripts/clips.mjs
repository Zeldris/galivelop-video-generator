// The recorded footage of a piece: reads video/clips.json, checks each file against its sha256 and draws out its frames
// to video/work/clips/<name>/, once for each file, parts and width. kit.clip shows them, and nothing plays by itself.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream, existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';
import { probe } from './sound.mjs';

const VERSION = 1; // of the extraction: raise it when the same clip would give other pixels
const FIELDS = ['file', 'sha256', 'parts', 'width'];
const EARLY = 0.002; // s: a frame this late still counts as on time (containers round their times to 1 ms)
const STAMP = 'stamp.json';

const object = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const inside = (folder, file) => { const r = relative(folder, file); return r !== '' && r !== '..' && !r.startsWith(`..${sep}`) && resolve(folder, r) === file; };

// ---- Pure: the shape of the file, without looking at the footage. Every error at once.
export function parseClips(text, video, fps) {
  let raw;
  try { raw = JSON.parse(text); } catch (e) { throw new Error(`clips.json is not valid JSON: ${e.message}`); }
  if (!object(raw)) throw new Error('clips.json must be an object: { "name": { "file", "sha256", "parts" } }');
  const errors = [];
  const out = [];
  for (const [name, clip] of Object.entries(raw)) {
    const bad = (why) => errors.push(`clip "${name}": ${why}`);
    if (!/^[A-Za-z0-9_-]+$/.test(name)) bad('a name has only letters, digits, "-" and "_"');
    if (!object(clip)) { bad('it must be { "file", "sha256", "parts" }'); continue; }
    for (const k of Object.keys(clip)) if (!FIELDS.includes(k)) bad(`"${k}" is not a field; there are ${FIELDS.join(', ')}`);
    const { file, sha256, parts, width } = clip;
    if (typeof file !== 'string' || !file.trim()) bad('"file" must be the path of the footage, from video/');
    else if (!inside(video, resolve(video, file))) bad(`"file" is ${file}: it must be inside video/`);
    if (width !== undefined && !(Number.isInteger(width) && width > 0)) bad(`"width" is ${JSON.stringify(width)}; it must be a whole number of pixels`);
    if (!Array.isArray(parts) || !parts.length) bad('"parts" must be a list of [start, end] in seconds of the file, at least one');
    else {
      let last = 0;
      parts.forEach((p, i) => {
        if (!Array.isArray(p) || p.length !== 2 || !p.every(Number.isFinite)) return void bad(`part ${i + 1} is not [start, end] in seconds`);
        const [a, b] = p;
        if (a < 0) bad(`part ${i + 1} starts at ${a}, before the file`);
        if (b <= a) bad(`part ${i + 1} ends (${b}) before it starts (${a})`);
        else if (Math.round((b - a) * fps) < 1) bad(`part ${i + 1} lasts ${+(b - a).toFixed(4)} s, less than a frame`);
        if (i && a < last) bad(`part ${i + 1} starts at ${a}, before the previous one ends (${last}): in order and not overlapping`);
        last = b;
      });
    }
    out.push({ name, file, sha256, parts, width });
  }
  if (errors.length) throw new Error(`clips.json: ${errors.join('\nclips.json: ')}`);
  return out;
}

// ---- The footage

async function hash(file) {
  const sum = createHash('sha256');
  for await (const chunk of createReadStream(file, { highWaterMark: 1 << 20 })) sum.update(chunk);
  return sum.digest('hex');
}

// Size as it is seen, how long its picture lasts and what ffmpeg needs to be told of its colours.
function look(file) {
  const { streams: [s], format } = JSON.parse(probe('-select_streams', 'V:0', '-show_entries',
    'stream=width,height,duration,start_time,sample_aspect_ratio,pix_fmt,color_space,color_transfer:stream_side_data=rotation:format=duration,start_time', '-of', 'json', file));
  if (!s) throw new Error('it has no picture');
  if (['smpte2084', 'arib-std-b67'].includes(s.color_transfer)) throw new Error('it is HDR, and its colours would come out wrong: convert it to bt709 first');
  const [x, y] = (s.sample_aspect_ratio ?? '').split(':').map(Number);
  let [w, h] = [Math.round(s.width * (x > 0 && y > 0 ? x / y : 1)), s.height];
  if (s.side_data_list?.some((d) => Math.abs(d.rotation) % 180 === 90)) [w, h] = [h, w];
  const start = Number(s.start_time) || 0;
  const [from, whole] = [Number(format.start_time) || 0, Number(format.duration)];
  const duration = Number(s.duration) > 0 ? start - from + Number(s.duration) : whole;
  // Untagged footage: what players do, bt709 from 720 lines up. ffmpeg would take bt601 at any size.
  const matrix = /^(yuv|nv|p0)/.test(s.pix_fmt) && (s.color_space ?? 'unknown') === 'unknown' && s.height >= 720 ? ':in_color_matrix=bt709' : '';
  return { w, h, duration, matrix };
}

function extract(clip, file, { w, h, matrix }, folder, fps) {
  const size = `${clip.width ?? w}:${Math.max(1, Math.round((h * (clip.width ?? w)) / w))}`;
  let first = 0;
  for (const [i, [a, b]] of clip.parts.entries()) {
    const want = Math.round((b - a) * fps);
    // From the key frame before the start, with nothing dropped: `fps` keeps the last frame that began by each instant,
    // also when it began long before (variable frame rate). `tpad` lends the last one if the file ends a hair short.
    const r = spawnSync('ffmpeg', ['-v', 'error', '-nostdin', '-y', '-noaccurate_seek', '-ss', a.toFixed(6), '-i', file, '-map', '0:V:0', '-vf',
      `settb=AVTB,setpts=PTS-${EARLY}/TB,fps=${fps}:start_time=0:round=up,tpad=stop=2:stop_mode=clone,`
      + `scale=${size}:flags=lanczos+accurate_rnd+full_chroma_int${matrix}:out_color_matrix=bt601:out_range=full,setsar=1,format=yuvj420p`,
      '-frames:v', String(want), '-c:v', 'mjpeg', '-q:v', '2', '-map_metadata', '-1', '-start_number', String(first), join(folder, '%05d.jpg').replaceAll('\\', '/')],
    { encoding: 'utf8', maxBuffer: 1 << 28 });
    if (r.error) throw new Error(r.error.code === 'ENOENT' ? 'ffmpeg not found; install it' : `ffmpeg: ${r.error.message}`);
    if (r.status !== 0) throw new Error(`ffmpeg ended with ${r.status ?? r.signal}\n${r.stderr.trim().split('\n').slice(-4).join('\n')}`);
    const got = readdirSync(folder).length - first;
    if (got !== want) throw new Error(`part ${i + 1} gave ${got} frames, expected ${want}: the file may be cut short`);
    first += want;
  }
}

const running = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };

async function ready(clip, video, work, fps) {
  const file = resolve(video, clip.file);
  if (!existsSync(file) || !statSync(file).isFile()) throw new Error(`${clip.file} is not in video/: the footage is kept out of git, copy it there`);
  if (!inside(realpathSync(video), realpathSync(file))) throw new Error(`${clip.file} is a link to a file outside video/: copy it there`);
  const sha256 = await hash(file);
  if (sha256 !== clip.sha256) throw new Error(`${clip.file} is not the file of its "sha256" (${clip.sha256}): this one is ${sha256}. Look at it, and write that one if it is right`);
  const seen = look(file);
  clip.parts.forEach(([, end], i) => {
    if (!(end <= seen.duration + 0.001)) throw new Error(`part ${i + 1} ends at ${end} and ${clip.file} lasts ${+seen.duration.toFixed(3)} s`);
  });
  if (clip.width > seen.w) throw new Error(`"width" is ${clip.width} and ${clip.file} has ${seen.w}: there are no more pixels`);

  const counts = clip.parts.map(([a, b]) => Math.round((b - a) * fps));
  const frames = counts.reduce((a, b) => a + b);
  const folder = join(work, clip.name);
  const stamp = JSON.stringify({ version: VERSION, sha256, parts: clip.parts, width: clip.width ?? seen.w, fps });
  const kept = join(folder, STAMP);
  if (!(existsSync(kept) && readFileSync(kept, 'utf8') === stamp && readdirSync(folder).length === frames + 1)) {
    mkdirSync(work, { recursive: true });
    // What an interrupted run left. A name has no dots, so these are never a clip.
    for (const old of readdirSync(work)) {
      const [name, pid, end] = old.split('.');
      if (name === clip.name && end === 'tmp' && !running(Number(pid))) rmSync(join(work, old), { recursive: true });
    }
    const fresh = `${folder}.${process.pid}.tmp`;
    try {
      rmSync(fresh, { recursive: true, force: true });
      mkdirSync(fresh);
      extract(clip, file, seen, fresh, fps);
      writeFileSync(join(fresh, STAMP), stamp);
      rmSync(folder, { recursive: true, force: true });
      renameSync(fresh, folder);
    } finally { rmSync(fresh, { recursive: true, force: true }); }
  }
  let at = 0;
  // `cuts`: the first frame after each jump.
  return { base: `${pathToFileURL(folder).href}/`, frames, cuts: counts.slice(0, -1).map((n) => (at += n)) };
}

// { name: { base, frames, cuts } } with every frame on disk, or null if the piece has no video/clips.json.
export async function readClips(piece, fps) {
  const video = join(piece, 'video');
  const list = join(video, 'clips.json');
  if (!existsSync(list)) return null;
  const out = {};
  const errors = [];
  for (const clip of parseClips(readFileSync(list, 'utf8'), video, fps)) {
    try { out[clip.name] = await ready(clip, video, join(video, 'work', 'clips'), fps); } catch (e) { errors.push(`clips.json: clip "${clip.name}": ${e.message}`); }
  }
  if (errors.length) throw new Error(errors.join('\n'));
  return out;
}
