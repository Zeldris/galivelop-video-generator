// The sound of a piece: reads video/sound.json, measures, levels and mixes the music and the voice, and checks the result.
// Same inputs, same mix: fixed gains measured beforehand and a limiter. Neither loudnorm (it rides the volume) nor
// sidechaincompress (it cuts the end at a point that changes from run to run).
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, rmSync } from 'node:fs';
import { basename, join } from 'node:path';

const TARGET = -14; // LUFS of the finished video, +-1
const PEAK = -1; // dBTP, measured in the MP4
const BITRATE = '384k';
const CEILING = -1.5; // dB of the limiter, lowered while the encoded peak goes over PEAK
const VOICE = -16; // LUFS of the voice before the final gain
const PAUSE = 6; // LU of the music under the voice level when nobody speaks
const MARGIN = 18; // LU of the music under the voice while it speaks
const BRIDGE = 1.5; // s: shorter pauses of the voice do not bring the music back
const [DOWN, HOLD, UP] = [0.3, 0.5, 0.5]; // s: the drop ends when the voice starts
const QUIET = 36; // dB under the loudness of a track: silence (-50 dB in a video at -14 LUFS)
const SILENCE = 0.5; // s
const SLACK = 0.3; // s around a declared silence
const FPS = 30;
const BPM = [40, 240]; // the range of a metronome: outside it, it is usually half or double time
const NEAR = 0.08; // s from a hit where its attack is looked for
const TIGHT = 0.03; // s: how close to its beat the request asks for a hit
// An attack: 10 ms that rise 6 dB over the 50 ms before (a steady tone never does: its peak power is only twice its mean)
// and come within 10 dB of the level of the 0.3 s from there. A fade-in does the first after silence, never the second.
const [BLOCK, BEFORE, RISE, AFTER, SHORT, RATE] = [0.01, 0.05, 4, 0.3, 10, 48000];
const AUDIO = ['wav', 'flac', 'mp3', 'ogg'];

// ---- Pure: no ffmpeg, no browser

const sec = (n) => `${Number(n.toFixed(2))}`;
const span = ([a, b]) => `${sec(a)}-${sec(b)} s`;

// `cuts` are the marks of the page (globalThis.CUTS of cuts.js), or null.
export function parseSound(text, cuts, duration) {
  let raw;
  try { raw = JSON.parse(text); } catch (e) { throw new Error(`sound.json is not valid JSON: ${e.message}`); }
  const object = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
  if (!object(raw)) throw new Error('sound.json must be an object');
  const errors = [];
  const known = ['character', 'cues', 'silences', 'margin', 'musicMarks', 'silent', 'pulse'];
  for (const k of Object.keys(raw)) if (!known.includes(k)) errors.push(`"${k}" is not a field; there are ${known.join(', ')}`);
  const mark = (name) => {
    if (!cuts || !Object.hasOwn(cuts, name)) {
      errors.push(cuts ? `"${name}" is not a mark of cuts.js; there are ${Object.keys(cuts).join(', ')}` : `"${name}" needs video/cuts.js, loaded by index.html, with globalThis.CUTS`);
      return NaN;
    }
    return inside(cuts[name], `mark "${name}"`);
  };
  const inside = (t, what) => {
    if (typeof t === 'number' && t >= 0 && t <= duration + 1 / FPS) return Math.min(t, duration);
    errors.push(`${what} is ${t}; it must be a second from 0 to ${duration}`);
    return NaN;
  };
  const { character = '', cues = {}, silences = [], margin = MARGIN, musicMarks = '', silent = false } = raw;
  if (typeof character !== 'string') errors.push('"character" must be a text');
  if (typeof musicMarks !== 'string') errors.push('"musicMarks" must be the text that `brief` prints');
  if (typeof silent !== 'boolean') errors.push('"silent" must be true or false');
  if (!(typeof margin === 'number' && margin >= PAUSE && margin <= 40)) errors.push(`"margin" is ${margin}; it must be a number of LU from ${PAUSE} to 40`);
  const out = { character, margin, musicMarks, silent, cues: [], silences: [] };
  if (!object(cues)) errors.push('"cues" must be an object: { "mark": "what sounds" }');
  else {
    for (const [name, what] of Object.entries(cues)) {
      if (typeof what !== 'string' || !what.trim()) errors.push(`cue "${name}" must say what sounds`);
      out.cues.push({ mark: name, at: mark(name), what });
    }
  }
  if (!Array.isArray(silences)) errors.push('"silences" must be a list of { "from", "to" }');
  else {
    silences.forEach((s, i) => {
      if (!object(s) || Object.keys(s).sort().join() !== 'from,to') { errors.push(`silence ${i + 1} must be { "from", "to" }, each a mark or a second`); return; }
      const [a, b] = [s.from, s.to].map((v) => (typeof v === 'string' ? mark(v) : inside(v, `silence ${i + 1}`)));
      if (a >= b) errors.push(`silence ${i + 1} ends (${b}) before it starts (${a})`);
      out.silences.push([a, b]);
    });
  }
  const pulse = (p) => {
    const fields = ['bpm', 'first', 'hits'];
    if (!object(p)) return void errors.push(`"pulse" must be { "bpm", "first", "hits" }`);
    if (silent === true) errors.push('"pulse" asks for music and "silent" is true');
    for (const k of Object.keys(p)) if (!fields.includes(k)) errors.push(`"${k}" is not a field of "pulse"; there are ${fields.join(', ')}`);
    const { bpm, hits } = p;
    const tempo = typeof bpm === 'number' && bpm >= BPM[0] && bpm <= BPM[1];
    if (!tempo) errors.push(`"pulse.bpm" is ${bpm}; it must be a number of beats per minute from ${BPM[0]} to ${BPM[1]}`);
    const first = inside(p.first, '"pulse.first"');
    out.pulse = { bpm, first, hits: [] };
    if (!Array.isArray(hits) || !hits.length || hits.some((h) => typeof h !== 'string')) return void errors.push('"pulse.hits" must be a list of marks of cuts.js, at least one');
    for (const name of new Set(hits.filter((h, i) => hits.indexOf(h) !== i))) errors.push(`"pulse.hits" repeats "${name}"`);
    for (const name of new Set(hits)) {
      const at = mark(name);
      if (!tempo || Number.isNaN(at) || Number.isNaN(first)) continue;
      const beat = first + Math.max(0, Math.round((at - first) * bpm / 60)) * 60 / bpm;
      // One frame, with room for the error of floating point.
      if (Math.abs(at - beat) > 1 / FPS + 1e-9) errors.push(`hit "${name}" is at ${sec(at)} s, off the pulse: the nearest beat is at ${sec(beat)} s`);
      out.pulse.hits.push({ mark: name, at, beat });
    }
    out.pulse.hits.sort((x, y) => x.at - y.at);
  };
  if (raw.pulse !== undefined) pulse(raw.pulse);
  if (errors.length) throw new Error(`sound.json: ${errors.join('\nsound.json: ')}`);
  out.cues.sort((x, y) => x.at - y.at);
  out.silences.sort((x, y) => x[0] - y[0]);
  return out;
}

// Changes when what the music follows moves: the length, a cue, a silence or the pulse. Not with names, texts or other marks.
export function fingerprint(duration, { cues, silences, pulse }) {
  const lists = [[duration], cues.map((c) => c.at), silences.flat()];
  if (pulse) lists.push([pulse.bpm, pulse.first, ...pulse.hits.map((h) => h.at)]);
  const times = lists.map((l) => l.map((t) => t.toFixed(2)));
  return createHash('sha256').update(JSON.stringify(times)).digest('hex').slice(0, 8);
}

// Stretches with voice: what is left between silences, joining those less than BRIDGE apart.
export function speech(silences, duration) {
  const out = [];
  let from = 0;
  for (const [a, b] of [...silences, [duration, duration]]) {
    if (a - from > 0.02) {
      if (out.length && from - out.at(-1)[1] < BRIDGE) out.at(-1)[1] = a; else out.push([from, a]);
    }
    from = b;
  }
  return out;
}

// ffmpeg expression of the gain of the music at second t: down by `depth` dB while someone speaks.
export function envelope(spans, depth) {
  const ramps = spans.map(([a, b]) => `clip(min((t-${(a - DOWN).toFixed(3)})/${DOWN},(${(b + HOLD + UP).toFixed(3)}-t)/${UP}),0,1)`);
  // A balanced tree of parentheses: ffmpeg cannot read a flat sum of about a hundred terms.
  const sum = (l) => (l.length < 2 ? l[0] ?? '0' : `(${sum(l.slice(0, l.length >> 1))}+${sum(l.slice(l.length >> 1))})`);
  return `pow(10,-${depth}*min(1,${sum(ramps)})/20)`;
}

// The silences that no declared one contains.
export function undeclared(found, declared) {
  const joined = [];
  for (const [a, b] of declared) {
    if (joined.length && a <= joined.at(-1)[1]) joined.at(-1)[1] = Math.max(b, joined.at(-1)[1]); else joined.push([a, b]);
  }
  return found.filter(([a, b]) => !joined.some(([x, y]) => a >= x - SLACK && b <= y + SLACK));
}

const beats = ({ bpm, first, hits }) => `
## Pulse

${bpm} beats per minute, steady; the first beat at second ${sec(first)}. Each hit is a clear attack on its beat, +-${TIGHT} s.

| Second | Hit |
|---|---|
${hits.map((h) => `| ${sec(h.beat)} | ${h.mark} |`).join('\n')}

Deliver with the file its beats per minute and the second of its first beat.
`;

export function brief(name, duration, sound, spans = []) {
  const list = (rows, none) => (rows.length ? rows : [none]).join('\n');
  // A hit is asked for on its beat, everywhere: its mark can be a frame away.
  const due = (t) => sound.pulse?.hits.find((h) => h.at === t)?.beat ?? t;
  return `# Music for ${name}

- **Length:** ${sec(duration)} s exactly, the tail of the last note included.
- **Character:** ${sound.character || 'not given'}
- **Format:** WAV, stereo, 48 kHz, 24-bit, no limiter, peak at -1 dBTP or less. Its volume is set in the edit.
- **Marks fingerprint:** \`${fingerprint(duration, sound)}\`. Return it with the file: it goes in \`musicMarks\` of \`video/sound.json\`.

## Marks

Each change falls on its second, +-0.2 s${sound.pulse ? `; a hit of the pulse, on its beat, +-${TIGHT} s` : ''}.

${sound.cues.length ? '| Second | Mark | What sounds |\n|---|---|---|\n' : ''}${list(sound.cues.map((c) => `| ${sec(due(c.at))} | ${c.mark} | ${c.what.replace(/\|/g, '\\|').replace(/\s+/g, ' ')} |`), 'None: free inside the character.')}
${sound.pulse ? beats(sound.pulse) : ''}
## Silences

The last note dies away by itself; no cut. Any other gap of ${SILENCE} s or more is rejected.

${list(sound.silences.map((s) => `- ${span(s.map(due))}`), 'None: it sounds from the first second to the last.')}

## Voice

${list(spans.map((s) => `- ${span(s)}: no leading melody`), 'No voice recorded yet.')}
`;
}

// ---- ffmpeg

function run(program, args, encoding = 'utf8') {
  const r = spawnSync(program, args, { encoding, maxBuffer: 1 << 28 });
  if (r.error) throw new Error(r.error.code === 'ENOENT' ? `${program} not found; install ffmpeg` : `${program}: ${r.error.message}`);
  if (r.status !== 0) throw new Error(`${program} ended with ${r.status ?? r.signal}\n${String(r.stderr).trim().split('\n').slice(-4).join('\n')}`);
  return r;
}
const ffmpeg = (...args) => run('ffmpeg', ['-hide_banner', '-nostats', '-nostdin', '-y', ...args]).stderr;
export const probe = (...args) => run('ffprobe', ['-v', 'error', ...args]).stdout;
const lasts = (file) => Number(probe('-show_entries', 'format=duration', '-of', 'csv=p=0', file));

const SAME = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo';
// Only those stretches, one after another. Not with aselect: in ffmpeg 8.0.1 it lets everything through, without a word.
const between = (spans) => [
  `asplit=${spans.length}${spans.map((_, i) => `[all${i}]`).join('')}`,
  ...spans.map(([a, b], i) => `[all${i}]atrim=${a.toFixed(3)}:${b.toFixed(3)},asetpts=PTS-STARTPTS[part${i}]`),
  `${spans.map((_, i) => `[part${i}]`).join('')}concat=n=${spans.length}:v=0:a=1`,
].join(';');

// Loudness (LUFS) and true peak (dBTP) of what comes out of the filters.
export function measure(file, filters = [], length = []) {
  const log = ffmpeg('-i', file, ...length, '-map', '0:a:0', '-af', [...filters, 'ebur128=peak=true:framelog=quiet'].join(','), '-f', 'null', '-');
  const end = log.slice(log.lastIndexOf('Summary:'));
  const read = (label) => { const v = new RegExp(`${label}:\\s+(\\S+)`).exec(end)?.[1]; return v === '-inf' ? -Infinity : Number(v); };
  return { loud: read('I'), peak: read('Peak') };
}

function silencesOf(file, level, shortest, duration) {
  const log = ffmpeg('-i', file, '-map', '0:a:0', '-af', `${SAME},apad=whole_dur=${duration},silencedetect=noise=${level.toFixed(1)}dB:d=${shortest}`, '-t', String(duration), '-f', 'null', '-');
  const at = (label) => [...log.matchAll(new RegExp(`silence_${label}: (-?[\\d.]+)`, 'g'))].map((m) => Math.max(0, Number(m[1])));
  const ends = at('end');
  return at('start').map((a, i) => [a, Math.min(duration, ends[i] ?? duration)]);
}

// The hits where the music has no attack close by. What the file does not cover counts as silence.
function unstruck(file, loud, hits, duration) {
  const pcm = run('ffmpeg', ['-v', 'error', '-nostdin', '-i', file, '-t', String(duration), '-map', '0:a:0', '-af', SAME, '-f', 's16le', '-'], 'buffer').stdout;
  const power = (from, length) => { // mean square, both channels
    const [a, n] = [Math.round(from * RATE), Math.round(length * RATE)];
    let sum = 0;
    for (let i = Math.max(0, 2 * a); i < Math.min(pcm.length / 2, 2 * (a + n)); i++) sum += (pcm.readInt16LE(2 * i) / 32768) ** 2;
    return sum / (2 * n);
  };
  const floor = 10 ** ((loud - QUIET) / 10); // under this, a rise is not heard
  const steps = Array.from({ length: 33 }, (_, i) => -NEAR + i * 0.005);
  return hits.filter(({ at }) => !steps.some((d) => {
    const now = power(at + d, BLOCK);
    return now > floor && now >= RISE * power(at + d - BEFORE, BEFORE) && SHORT * now >= power(at + d, AFTER);
  }));
}

const find = (piece, name) => AUDIO.map((x) => join(piece, 'video', `${name}.${x}`)).find(existsSync);

// Music by code was removed (GVV-40): a piece that still has its score is turned away, so that nobody expects to hear it.
export function scoreRejection(piece) {
  return existsSync(join(piece, 'video', 'score.mjs'))
    ? 'video/score.mjs: music by code was removed; delete that file, and ask for the music with `video.mjs brief <piece>`' : null;
}

export function readSound(piece, cuts, duration) {
  const file = join(piece, 'video', 'sound.json');
  return existsSync(file) ? parseSound(readFileSync(file, 'utf8'), cuts, duration) : null;
}

function readVoice(piece, duration) {
  const file = find(piece, 'voice');
  if (!file) return null;
  const { loud } = measure(file);
  if (!(loud > -70)) return { file, loud, spans: [] };
  return { file, loud, gain: VOICE - loud, spans: speech(silencesOf(file, loud - 25, 0.25, duration), duration) };
}

export function request(piece, name, duration, cuts) {
  const retired = scoreRejection(piece);
  if (retired) throw new Error(retired);
  const sound = readSound(piece, cuts, duration);
  if (!sound) throw new Error('brief needs video/sound.json: what sounds at each mark (FORMAT.md)');
  if (sound.silent) throw new Error('sound.json says "silent": true: there is no music to ask for');
  return brief(name, duration, sound, readVoice(piece, duration)?.spans);
}

// Everything known before mixing: which tracks there are, their gains, and what is wrong with them.
export async function prepare(piece, duration, cuts) {
  const sound = readSound(piece, cuts, duration);
  const { silences: declared, margin, musicMarks, silent } = sound ?? parseSound('{}', cuts, duration);
  const [issues, warnings] = [[], []];
  const plan = { duration, silent, issues, warnings };
  const music = find(piece, 'music');
  const retired = scoreRejection(piece);
  if (retired) issues.push(retired);
  if (silent) {
    const there = [music, find(piece, 'voice')].filter(Boolean);
    if (there.length) issues.push(`sound.json says "silent": true, but there is ${there.map((f) => basename(f)).join(', ')}`);
    return plan;
  }
  const voice = readVoice(piece, duration);
  if (!music && !voice) issues.push('the video has no sound: add video/music.wav (ask for it with `video.mjs brief <piece>`), or write "silent": true in video/sound.json');
  if (voice) {
    const spoken = lasts(voice.file);
    if (!(spoken <= duration)) issues.push(`${voice.file} lasts ${spoken.toFixed(1)} s and the video ${duration} s: the end would be cut`);
    if (!voice.spans.length) { issues.push(`${basename(voice.file)} is silent`); return plan; }
    plan.voice = voice;
  }
  const told = (list) => { for (const s of list) issues.push(`undeclared silence at ${span(s)}: fill it, or add it to "silences" of video/sound.json`); };
  if (!music) {
    // Voice alone: only pauses long enough to bring music back count.
    if (voice) told(undeclared(silencesOf(voice.file, voice.loud - QUIET, BRIDGE, duration), declared));
    return plan;
  }

  const { loud } = measure(music, [], ['-t', String(duration)]);
  if (!(loud > -70)) { issues.push(`${basename(music)} is silent; if that is on purpose, remove it and write "silent": true in video/sound.json`); return plan; }
  const long = lasts(music);
  if (long < duration - 0.05 && undeclared([[long, duration]], declared).length) {
    issues.push(`${basename(music)} lasts ${long.toFixed(1)} s and the video ${sec(duration)} s: it does not cover ${span([long, duration])}`);
  }
  if (long > duration + 0.05) warnings.push(`${basename(music)} lasts ${long.toFixed(1)} s and the video ${sec(duration)} s: its end is cut`);
  const now = sound && fingerprint(duration, sound);
  if (!musicMarks) warnings.push(`nobody knows which marks ${basename(music)} was made for: write the fingerprint of its brief in "musicMarks" of video/sound.json`);
  else if (musicMarks !== now) issues.push(`${basename(music)} was made for other marks (${musicMarks}; now ${now}): ask for it again with \`brief\``);
  told(undeclared(silencesOf(music, loud - QUIET, SILENCE, Math.min(long, duration)), declared));
  for (const hit of sound?.pulse ? unstruck(music, loud, sound.pulse.hits, duration) : []) {
    warnings.push(`${basename(music)} has no attack within ${NEAR} s of hit "${hit.mark}" (${sec(hit.at)} s): listen to it there`);
  }

  plan.music = { file: music, gain: (voice ? VOICE - PAUSE : TARGET) - loud };
  if (voice) {
    plan.music.env = envelope(voice.spans, margin - PAUSE);
    const said = measure(voice.file, [SAME, between(voice.spans)]).loud + voice.gain;
    const under = measure(music, [musicChain(plan), between(voice.spans)], ['-t', String(duration)]).loud;
    plan.distance = said - under;
    if (!(plan.distance >= margin - 1)) {
      issues.push(`the music is ${plan.distance.toFixed(1)} LU under the voice and it must be ${margin}: it is louder there than in the rest; ask for it softer under the voice`);
    }
  }
  return plan;
}

// Frames of 10 ms, so that the gain moves smoothly.
const musicChain = ({ music, duration }) => `${SAME},asetnsamples=n=480,volume=${music.gain.toFixed(2)}dB:precision=float${music.env ? `,volume='${music.env}':eval=frame:precision=float` : ''},apad=whole_dur=${duration}`;
const voiceChain = ({ voice, duration }) => `${SAME},volume=${voice.gain.toFixed(2)}dB:precision=float,apad=whole_dur=${duration}`;

const wrong = (issues) => new Error(`the sound of the finished video is wrong\n- ${issues.join('\n- ')}`);

const offTarget = ({ loud, peak }) => {
  const issues = [];
  if (!(Math.abs(loud - TARGET) <= 1)) issues.push(`it is at ${loud} LUFS; it must be ${TARGET} +-1`);
  if (!(peak <= PEAK)) issues.push(`its peak is ${peak} dBTP; it must be ${PEAK} or less`);
  return issues;
};

// Mixes, levels and encodes the sound alone, so that what is wrong with it is known before there is a picture.
export function master(plan, work) {
  const { music, voice, duration } = plan;
  if (plan.silent) return null;
  const [pre, mix, file] = ['pre.wav', 'mix.wav', 'sound.m4a'].map((f) => join(work, f));
  const end = ['-t', String(duration), '-c:a', 'pcm_f32le', '-bitexact', pre];
  if (music && voice) {
    ffmpeg('-i', voice.file, '-i', music.file, '-filter_complex',
      `[0:a:0]${voiceChain(plan)}[v];[1:a:0]${musicChain(plan)}[m];[v][m]amix=inputs=2:duration=shortest:normalize=0[a]`, '-map', '[a]', ...end);
  } else ffmpeg('-i', (music ?? voice).file, '-map', '0:a:0', '-af', music ? musicChain(plan) : voiceChain(plan), ...end);
  let gain = TARGET - measure(pre).loud;
  let ceiling = CEILING;
  let heard;
  // The encoder can raise the peak over the limiter's ceiling: then the ceiling goes down, a few times at most.
  for (let attempt = 0; attempt < 4; attempt++) {
    // What the limiter takes off is given back, a few times at most.
    for (let i = 0; i < 4; i++) {
      ffmpeg('-i', pre, '-af', `volume=${gain.toFixed(2)}dB:precision=float,aresample=192000,alimiter=limit=${sec(ceiling)}dB:attack=5:release=50:level=false:latency=true,aresample=48000,apad=whole_dur=${duration}`,
        '-t', String(duration), '-c:a', 'pcm_s24le', '-bitexact', mix);
      const off = TARGET - measure(mix).loud;
      if (Math.abs(off) < 0.2) break;
      gain += off;
    }
    ffmpeg('-i', mix, '-map', '0:a:0', '-c:a', 'aac', '-b:a', BITRATE, '-map_metadata', '-1', '-bitexact', file);
    heard = measure(file);
    if (heard.peak <= PEAK) break;
    ceiling -= heard.peak - PEAK + 0.1;
  }
  rmSync(pre);
  const issues = offTarget(heard);
  if (issues.length) {
    throw wrong([...issues, music ? 'the music has hits far louder than the rest: ask for it more compact'
      : 'the voice has peaks far louder than the rest: record it more even']);
  }
  return { file, ...heard };
}

// Puts the sound of `master` on `picture` without touching its image, and checks the MP4 it leaves in `out`.
export function mount(plan, picture, out, work, sound = master(plan, work)) {
  const film = ['-c', 'copy', '-map_metadata', '-1', '-bitexact', '-movflags', '+faststart', out];
  if (plan.silent) ffmpeg('-i', picture, '-map', '0:v:0', ...film);
  // -b:a on a copy only writes the rate the sound was encoded at, which the .m4a does not keep.
  else ffmpeg('-i', picture, '-i', sound.file, '-map', '0:v:0', '-map', '1:a:0', '-b:a', BITRATE, ...film);
  const { issues, text } = verify(out, plan.silent, sound);
  if (issues.length) throw wrong(issues);
  return plan.distance === undefined ? text : `${text}, music ${plan.distance.toFixed(1)} LU under the voice`;
}

// `heard`: the loudness and peak of its sound, if they are already known.
export function verify(file, silent = false, heard = null) {
  const { streams } = JSON.parse(probe('-show_entries', 'stream=codec_type,duration', '-of', 'json', file));
  const [image, audio] = ['video', 'audio'].map((k) => streams.find((s) => s.codec_type === k));
  if (silent) return { issues: audio ? ['it has sound and sound.json says "silent": true'] : [], text: 'silent on purpose' };
  if (!audio) return { issues: ['it has no sound'], text: '' };
  const { loud, peak } = heard ?? measure(file);
  const issues = offTarget({ loud, peak });
  const [lasting, seen] = [audio, image].map((s) => Number(s.duration));
  if (!(Math.abs(lasting - seen) <= 1 / FPS + 0.001)) issues.push(`its sound lasts ${lasting.toFixed(2)} s and its image ${seen.toFixed(2)} s`);
  return { issues, text: `${loud} LUFS, peak ${peak} dBTP` };
}
