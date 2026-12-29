# Video piece format

Engine: `scripts/video.mjs check|stills|render|brief|mix <piece>`.

## `video/index.html`

- `<meta name="gw-size" content="1920x1080">` (or `1080x1080`, `1080x1920`); the body has exactly that size.
- `window.video = { duration, poster, seek(t) }`. **`seek(t)` is a pure function of `t`**: no CSS animation, timers,
  `Math.random` or state kept between calls, because frames are drawn out of order by several pages.
- `poster` is the second used as cover, and also as frame 0, so a feed never shows an empty first frame. Choose one
  where the main sentence is fully visible.
- Mark each text the viewer must read with `data-read`: `check` demands about 0.3 s per word of stillness, and warns,
  without failing, when a screen of text stays under `max(2, E + 0.5 + characters/15)` s (17 in `<html lang="en">`; code
  counts twice; `E`: until the text is whole and still) or, without voice, over `max(1.3×most, most+1.5)`, where `most`
  is `max(2, E + 0.5 + 1.25×characters/15 + 3)`: the page declares neither a moving background nor the images to look
  at, so the maximum allows for both. A number that runs or a cursor that blinks at the end does not start a new screen.
  Text that stays from the screen before is not counted again. **Highlight the line to read** in code and terminals (class
  `hi`, `<mark>` or `data-hi`, on the line, inside `<code>`/`<pre>` or with `white-space: pre`): then only the highlighted
  lines of code count and the rest is scenery. A highlighted line counts twice in `<code>`/`<pre>` or if it is a command
  (starts with `$ ` or `> `), once if it is terminal output. With voice these warnings are only a guide: the rule was
  calibrated without it.
- **Nothing paints over a visible `<img>` unless it is declared.** `check` looks every 0.1 s at the real stacking order and
  rejects shapes, text, backgrounds and borders on top of an image, saying what covers which image and when. If it is on
  purpose, write `data-over` on the element or on an ancestor that does not hold that image; if not, put it behind.
  Transparent pixels do not count. Not checked: an `<img>` over another, an image covering something else, shadows and
  outlines, and drawings that are not `<img>` (CSS backgrounds, canvas, SVG).
- The network is blocked: fonts and images are local files with relative paths, inside `video/`. Copy each font to
  `video/fonts/` with its licence next to it, and version both: a path into another repo breaks the piece on another machine.
- `window.kit` (`scripts/kit.js`): `scenes` (which scene is laid out), `show` (enter and leave), `p` (eased progress),
  `type`, `count`, `clamp`, `out`, `inOut`, and the two that give the look:
  - `camera(t, world, [[from, dur, x, y, width], …])` moves a frame-sized layer so that each rectangle fills the frame in turn.
  - `wipe(t, sel, from, to, { side })` uncovers an element from one side and covers it again.
- Depth, ambient, light, a camera push and recorded footage, for a trailer: [`TRAILER.md`](TRAILER.md).
- Diagrams and charts, also in `window.kit` (`scripts/diagram.js`). SVG and DOM only; `from` and `dur` in seconds. A selector
  that finds nothing, `NaN`, an infinite or a negative `dur` is an error that names the function.
  - `each(t, sel, from, step, fn)` calls `fn(t, element, from + i·step, i)`, one after another.
    `kit.each(t, '.name', 1, 0.3, (t, e, at) => kit.show(t, e, at))`
  - `draw(t, sel, from, dur, { ease })` traces an SVG `path`, `line`, `polyline`, `polygon`, `circle`, `ellipse` or `rect`;
    nothing shows before `from`. No `stroke-dasharray` of its own and no `vector-effect="non-scaling-stroke"` (same for
    `link`). A path of several runs (`M…M…`) traces them all at once. `kit.draw(t, '#ring', 2, 0.8)`
  - `link(t, path, a, b, from, dur, { bend, gap, sides, ease })` sets the `d` of an SVG `path` from element `a` to element `b`
    and traces it. It leaves and arrives by the facing sides (or `sides: ['right', 'left']`), `gap` (8) off the edge; `bend`
    moves its middle that far to the left of the way it goes. `gap` and `bend` are in the svg's units (px without a
    `viewBox`). Give the path `fill="none"`; a `marker-end` shows at `b` from the start of the trace. Call it after moving `a`, `b` and the camera. `a` and `b` that overlap are an
    error unless `sides` is given, and so are facing sides closer than twice `gap`; while either is `display: none`, no line. `kit.link(t, '#ab', '#a', '#b', 3, 0.6, { bend: 30 })`
  - `along(t, sel, path, from, dur, { turn, ease })` carries an HTML or SVG element, centred, along an SVG shape; hidden
    before `from` and on arrival. `turn: true` rotates it with the line. It owns the element's `transform` and `visibility`
    (put `show` on a wrapper). No shared parent is needed, but the path must be rendered (not in `<defs>`; `stroke="none"`
    is fine). While the path has no `d` (a `link` not started), the element is hidden. `kit.along(t, '#dot', '#ab', 4, 1)`
  - `plot({ box: [x, y, w, h], x: [min, max], y: [min, max], cut })` is a chart's frame, `y` upwards: `const g =
    kit.plot({ box: [100, 100, 800, 400], x: [0, 6], y: [0, 1] })`. `g.X(v)` and `g.Y(v)` place your axis marks. Data
    outside `x` or `y` is an error.
    - `g.line(t, path, [[x, y], …], from, dur)` reveals along `x` at a constant rate (the whole `x` range takes `dur`, so
      with `dur` = the range in seconds it follows the audio). `null` or `[x, null]` cuts it; a lone point is a dot (the
      path gets a round cap). `x` must increase.
    - `g.morph(t, path, before, after, from, dur)` turns one line into another with the same `x` and gaps. It shows `before`
      until `from`, so call `g.line` instead while the line is still being revealed.
    - `g.bars(t, rects, values, from, dur, { step })` sets `y` and `height` of one `rect` per value, growing from zero (the
      `x` and `width` are yours), `step` seconds apart (0). Zero must be in `y`; `cut: true` allows a cut axis, which the
      piece has to say on screen.
  - `num(lang, decimals)` formats for `count`: `kit.count(t, '#v', 1, 1, 0, 0.6, kit.num('es', 2))` ends in `0,60`.

## What works

- The length of the type, one idea per screen, a new framing as often as `Rhythm per type` in [`TYPES.md`](TYPES.md) says. If
  `check` asks for more time, cut words before adding seconds.
- Titles of 150 px or more and nothing that matters under 40 px on a 1920 canvas: it is watched on a phone.
- Show the real thing (images, terminal output, screens). Data about people or customers is invented and labelled so.
- Give an image box the ratio of its image; `object-fit: cover` cuts logos and mottos baked into it.

## The look

Approved by the user on the reference piece the project note names, if any. The same for every project; the brand changes its skin.

1. **Fill the frame.** The project's art covers it from second 0. A title over an empty background with a box under it is the
   look to avoid.
2. **One world, one camera.** Art, screen and motif share a layer; `camera` goes into the screen, to the line that matters, and
   back out. Changes of framing are camera moves or a `wipe` in the accent, not dry cuts (a trailer does cut: `Trailer` in
   [`TYPES.md`](TYPES.md)). No spins or shakes.
3. **The real thing, close.** A terminal or screen is cropped to the 4 to 8 rows that matter. Never crop a word in half.
4. **The motif carries the fact.** Real values become shapes, at scale, next to the real output. When the product does not draw
   them, a note on screen says so.
5. **Few words.** Three or four titles of 2 to 5 words on slabs of the accent, plus the closing. Text to be read stays outside
   the layer the camera moves, or the camera stops.
6. **Something moves every 2 to 5 s**, and each move means something: appears, is measured, ends.
7. **Close on a large plane of the accent** with logo, name, one line and the address, still for 3 s.

Detailed art weighs more (about 10 MB for 25 s), and some networks compress hard: look at the video once uploaded.

## Music, `video/music.wav`

`.wav`, `.flac`, `.mp3` or `.ogg`, as long as the video. It is asked for, not made here ([`CONTENTS.md`](CONTENTS.md)):
`video.mjs brief <piece>` prints the request from `video/sound.json`.

Music by code was removed: a piece that still has a `video/score.mjs` is rejected. Delete the file and ask for its music.

## Sound script, `video/sound.json` (optional)

```json
{
  "character": "Slow waltz, 92 BPM, music box. No drums, no hits.",
  "cues": { "idea": "the motif, simple", "quote": "music box alone" },
  "silences": [{ "from": "behind", "to": "where" }, { "from": 58.8, "to": "quote" }],
  "margin": 18,
  "musicMarks": "d3116005"
}
```

- **Marks** are the names of `globalThis.CUTS` in `video/cuts.js`, the only place with the times of the piece, loaded by
  `index.html`. `cues` takes marks; `silences` takes marks or seconds, but only marks move with a cut.
- `pulse` (optional): `{ "bpm": 100, "first": 0, "hits": ["lamp", "take"] }`, for hits on the beat. `bpm` from 40 to 240,
  `first` the second of the first beat, `hits` marks, each once, within a frame (1/30 s) of a beat: `check` rejects one that
  is off and gives the nearest beat. `brief` asks for that tempo and those hits. `check` warns, without failing, if it finds
  no attack in the music within 0.08 s of a hit: listen there. Not with `silent`.
- `margin`: LU of the music under the voice, 18 by default, from 6 to 40.
- `musicMarks`: the fingerprint of the brief the music was made from. If the length, a cue, a silence or the pulse moves later, `check` rejects
  the music. Without it, only a warning.
- `"silent": true`: a video without sound on purpose. It has no audio track, so no music or voice may be there.

## Narration (optional)

`video/voice.wav` (or `.flac`, `.mp3`, `.ogg`) starts at second 0 and cannot be longer than the video. The music drops before it
speaks and comes back only in pauses of 1.5 s or more. The video must still be understood without sound: what the voice says is
also on screen, shorter.

## Mix

`render` mixes at the end. To change only the sound, `video.mjs mix <piece>` replaces the audio of `media/video.mp4` and copies its
image. If a cut moved, `render` again: `mix` sees a different length, not a different image.

`check`, `render` and `mix` reject music that does not cover the video, a gap of 0.5 s or more that is not in `silences`
(1.5 s if there is only a voice), and music too close to the voice. `render` and `mix` also measure the MP4: -14 LUFS ±1, peak of
-1 dBTP or less, sound as long as the image; `render` rejects a sound it cannot level before drawing the frames. `check` measures
`media/video.mp4` the same way if it is there. Nothing here can tell whether the music is good, whether it changes at its cues, or
whether a declared silence is really silent.

## Files

Versioned: `sheet.md`, `share.md`, `video/index.html`, `video/cuts.js`, `video/sound.json`, `video/fonts/` with the licences, the
images, music and narration it uses, and `media/poster.jpg`. An `internal` piece has no `share.md`.
`video/renders.jsonl` is versioned too: `render` adds a line with when it ran, how long it took and whether it worked.
Not versioned, by `.gitignore` before the first render: `video/work/`, `video/clips/` (footage) and `media/video.mp4`, which `render` makes again. It
replaces `media/` only when the new video is complete and its sound is right.
