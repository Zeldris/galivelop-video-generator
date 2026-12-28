#!/usr/bin/env node
// Checks that every voice recording of a piece is heard whole in the finished video: none is split by a silence that the
// recording does not have, and no long gap is left between two of them.
//
//   node voices.mjs <video.mp4> <voices.json>
//
// <voices.json> lists the recordings in order, relative to its folder: ["voz/01.wav", ...], or
// {"files": [...], "maxGap": 4, "why": "..."} when a longer gap is wanted. video.mjs render reads video/voices.json.
import { spawnSync } from 'node:child_process';
import { readFileSync, realpathSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const STEP = 0.01; // s of each envelope value
const MAX_GAP = 2; // s heard between the end of a recording and the start of the next
const [SAME, SURE, REACH] = [0.8, 0.93, 12]; // correlations of levels, s
const PER = 80; // samples in a STEP
// The waveform is compared in short blocks, from the first sample to the last: samples of a block and of a hop, the level
// (of the usual one) under which a block is too quiet to be judged, the correlation under which it is not the recording,
// and the bad blocks in a row that make a fault.
const [BLOCK, BHOP, QUIET, HEARD, RUN] = [1600, 800, 0.3, 0.5, 2];
const START = 800; // the start has a shorter block of its own: a whole block hides a few lost milliseconds

// The sound of a file at 8 kHz, and the level of each STEP of it.
function read(file) {
  const done = spawnSync('ffmpeg', ['-v', 'error', '-i', file, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], { maxBuffer: 1 << 28 });
  if (done.status !== 0) throw new Error(`ffmpeg could not read ${file}: ${String(done.stderr).trim()}`);
  const pcm = new Int16Array(done.stdout.buffer, done.stdout.byteOffset, done.stdout.length >> 1);
  const env = new Float64Array(Math.floor(pcm.length / PER));
  for (let i = 0; i < env.length; i++) env[i] = rms(pcm, i * PER, PER);
  return { pcm, env };
}

function rms(x, from, n) {
  let sum = 0;
  for (let k = from; k < from + n; k++) sum += x[k] * x[k];
  return Math.sqrt(sum / n);
}

// Pearson correlation of part[from, from+n) against film[at, at+n).
function match(part, from, film, at, n) {
  if (at < 0 || at + n > film.length) return -1;
  let a = 0; let b = 0; let aa = 0; let bb = 0; let ab = 0;
  for (let k = 0; k < n; k++) {
    const x = part[from + k]; const y = film[at + k];
    a += x; b += y; aa += x * x; bb += y * y; ab += x * y;
  }
  const d = Math.sqrt((aa - (a * a) / n) * (bb - (b * b) / n));
  return d > 0 ? (ab - (a * b) / n) / d : -1;
}

// The first place where it sounds surely the same, so a similar stretch further on is not taken for it.
function next(part, from, film, first, last, n) {
  for (let k = first; k <= last; k++) {
    if (match(part, from, film, k, n) >= SURE) return best(part, from, film, k, Math.min(last, k + 10), n);
  }
  return { at: -1, r: -1 };
}

function best(part, from, film, first, last, n) {
  let at = -1; let r = -1;
  for (let k = first; k <= last; k++) {
    const c = match(part, from, film, k, n);
    if (c > r) { r = c; at = k; }
  }
  return { at, r };
}

// The sample of the film where part[0] sounds, to the sample, around step `at`: taken from 3 s of it after `from`.
function align(part, film, at, from) {
  const n = Math.min(3 * 8000, part.length - from);
  let off = at * PER; let r = -1;
  for (let k = at * PER - 2 * PER; k <= at * PER + 2 * PER; k++) {
    const c = match(part, from, film, k + from, n);
    if (c > r) { r = c; off = k; }
  }
  return off;
}

// The first and last loud blocks of the first stretch of the recording that does not sound at `off`, or null.
function fault(part, film, off) {
  const starts = [];
  for (let k = 0; k + BLOCK < part.length; k += BHOP) starts.push(k);
  starts.push(Math.max(0, part.length - BLOCK)); // the tail has its own block
  const n = Math.min(BLOCK, part.length);
  const levels = starts.map((k) => rms(part, k, n));
  const usual = [...levels].sort((x, y) => x - y)[Math.floor(levels.length * 0.75)];
  if (rms(part, 0, Math.min(START, part.length)) >= usual * QUIET && match(part, 0, film, off, Math.min(START, part.length)) < HEARD) {
    return { from: 0, to: 0 };
  }
  let run = [];
  for (let i = 0; i < starts.length; i++) {
    if (levels[i] < usual * QUIET) continue;
    if (match(part, starts[i], film, off + starts[i], n) < HEARD) run.push(starts[i]);
    else if (run.length >= RUN || run[0] === 0) break;
    else run = [];
  }
  // A single bad block counts at either end, where there is nothing after it to make a run.
  const edge = run.length && (run[0] === 0 || run[run.length - 1] === starts[starts.length - 1]);
  return run.length >= RUN || edge ? { from: run[0], to: run[run.length - 1] } : null;
}

// What is wrong with a stretch that does not sound in its place: split, cut, or something else.
function say(name, part, film, env, off, { from, to }) {
  const n = Math.min(8000, part.pcm.length);
  const at = Math.min(from, part.pcm.length - n);
  const step = Math.round(at / PER);
  const here = Math.round(off / PER) + step;
  const size = Math.floor(n / PER);
  const found = best(part.env, step, env, here - REACH / STEP, here + REACH / STEP, size);
  const second = Number(((off + from) / 8000).toFixed(1));
  if (found.r >= SAME) {
    let sample = found.at * PER; let r = -1;
    for (let k = found.at * PER - 2 * PER; k <= found.at * PER + 2 * PER; k++) {
      const c = match(part.pcm, at, film, k, n);
      if (c > r) { r = c; sample = k; }
    }
    const moved = (sample - at - off) / 8000;
    const atStart = from === 0 && to + BLOCK < part.pcm.length;
    if (r >= HEARD && Math.abs(moved) > 0.05) {
      const s = Number(Math.abs(moved).toFixed(1));
      if (atStart ? moved < 0 : moved > 0) return `${name} is split: ${s} s of silence are inside it near second ${second} of the video`;
      return `${name} is cut: ${s} s of it are missing near second ${second} of the video`;
    }
  }
  return `${name} does not sound as recorded near second ${second} of the video`;
}

export function voiceIssues(video, list) {
  const raw = JSON.parse(readFileSync(list, 'utf8'));
  const { files, maxGap = MAX_GAP, why } = Array.isArray(raw) ? { files: raw } : raw;
  if (!Array.isArray(files) || !files.length) return [`${list}: it lists no recording`];
  if (maxGap > MAX_GAP && !why) return [`${list}: "maxGap" over ${MAX_GAP} s needs "why"`];
  const film = read(video);
  const issues = [];
  const sec = (steps) => Number((steps * STEP).toFixed(1));
  let after = 0; // step of the film where the previous recording ends
  files.forEach((name, i) => {
    const wav = read(resolve(dirname(list), name));
    const loud = wav.env.reduce((m, v) => Math.max(m, v), 0) * 0.03;
    const a = wav.env.findIndex((v) => v > loud);
    let b = wav.env.length - 1;
    while (b > a && !(wav.env[b] > loud)) b--;
    const part = { env: wav.env.subarray(a, b + 1), pcm: wav.pcm.subarray(a * PER, (b + 1) * PER) };
    // The head of the recording finds where it starts; a shorter one when the split is right at the beginning.
    let head = { at: -1, r: -1 };
    let skip = 0; // step of the recording where the stretch that was found begins
    const from = Math.max(0, after - 100); // a recording without its start seems to begin before the previous one ends
    // Last, a stretch a second further in: a start that was split or cut does not hide where the rest is.
    for (const [start, size] of [[0, 300], [0, 120], [100, 300]]) {
      const n = Math.min(size, part.env.length - start);
      if (n <= 0) continue;
      const last = film.env.length - n;
      const early = next(part.env, start, film.env, from + start, last, n);
      head = early.r >= SURE ? early : best(part.env, start, film.env, from + start, last, n);
      skip = start;
      if (head.r >= SAME) break;
    }
    if (head.r < SAME) { issues.push(`${name} is not heard in the video after second ${sec(after)}`); return; }
    const at = head.at - skip;
    if (i && sec(at - after) > maxGap) issues.push(`${sec(at - after)} s of gap before ${name}, at second ${sec(after)}; at most ${maxGap}`);
    const off = align(part.pcm, film.pcm, at, skip * PER);
    const bad = fault(part.pcm, film.pcm, off);
    if (bad) issues.push(say(name, part, film.pcm, film.env, off, bad));
    after = Math.round(off / PER) + part.env.length;
  });
  return issues;
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [video, list] = process.argv.slice(2);
  if (!list) { console.error('usage: node voices.mjs <video.mp4> <voices.json>'); process.exit(2); }
  const issues = voiceIssues(video, list);
  console.log(issues.length ? `${video}: voice is wrong\n- ${issues.join('\n- ')}` : `${video}: every recording is heard whole`);
  process.exit(issues.length ? 1 : 0);
}
