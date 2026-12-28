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
const [WIN, HOP, SAME, SURE, SHIFT, REACH] = [150, 25, 0.8, 0.93, 0.08, 12]; // window and hop (steps), correlations, s, s

function envelope(file) {
  const done = spawnSync('ffmpeg', ['-v', 'error', '-i', file, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], { maxBuffer: 1 << 28 });
  if (done.status !== 0) throw new Error(`ffmpeg could not read ${file}: ${String(done.stderr).trim()}`);
  const pcm = new Int16Array(done.stdout.buffer, done.stdout.byteOffset, done.stdout.length >> 1);
  const out = new Float64Array(Math.floor(pcm.length / 80));
  for (let i = 0; i < out.length; i++) {
    let sum = 0;
    for (let k = i * 80; k < i * 80 + 80; k++) sum += pcm[k] * pcm[k];
    out[i] = Math.sqrt(sum / 80);
  }
  return out;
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

export function voiceIssues(video, list) {
  const raw = JSON.parse(readFileSync(list, 'utf8'));
  const { files, maxGap = MAX_GAP, why } = Array.isArray(raw) ? { files: raw } : raw;
  if (!Array.isArray(files) || !files.length) return [`${list}: it lists no recording`];
  if (maxGap > MAX_GAP && !why) return [`${list}: "maxGap" over ${MAX_GAP} s needs "why"`];
  const film = envelope(video);
  const issues = [];
  const sec = (steps) => Number((steps * STEP).toFixed(1));
  let after = 0; // step of the film where the previous recording ends
  files.forEach((name, i) => {
    const wav = envelope(resolve(dirname(list), name));
    const loud = wav.reduce((m, v) => Math.max(m, v), 0) * 0.03;
    const a = wav.findIndex((v) => v > loud);
    let b = wav.length - 1;
    while (b > a && !(wav[b] > loud)) b--;
    const part = wav.subarray(a, b + 1);
    // The head of the recording finds where it starts; a shorter one when the split is right at the beginning.
    let head = { at: -1, r: -1 };
    for (const size of [300, 120]) {
      const n = Math.min(size, part.length);
      const early = next(part, 0, film, after, film.length - n, n);
      head = early.r >= SURE ? early : best(part, 0, film, after, film.length - n, n);
      if (head.r >= SAME) break;
    }
    if (head.r < SAME) { issues.push(`${name} is not heard in the video after second ${sec(after)}`); return; }
    if (i && sec(head.at - after) > maxGap) issues.push(`${sec(head.at - after)} s of gap before ${name}, at second ${sec(after)}; at most ${maxGap}`);
    let off = head.at;
    let seen = 0; let lost = 0;
    for (let from = 0; from + WIN <= part.length; from += HOP) {
      const w = part.subarray(from, from + WIN);
      if (w.reduce((m, v) => Math.max(m, v), 0) <= loud * 5) continue; // too quiet to be told apart
      seen++;
      const near = Math.round(SHIFT / STEP);
      const here = best(part, from, film, off + from - near, off + from + near, WIN);
      if (here.r >= SAME) continue;
      const later = next(part, from, film, off + from + near + 1, off + from + Math.round(REACH / STEP), WIN);
      if (later.r >= SAME && later.r - here.r > 0.15) {
        const added = later.at - from - off;
        issues.push(`${name} is split: ${sec(added)} s of silence are inside it near second ${sec(off + from)} of the video`);
        off += added;
      } else lost++;
    }
    if (lost > seen / 3) issues.push(`${name} does not sound as recorded from second ${sec(head.at)} of the video`);
    after = off + part.length;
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
