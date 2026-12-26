# Trailer pieces

Depth, air, cuts on the beat and recorded footage. More of `window.kit` (`scripts/trailer.js`), on the files of
[`FORMAT.md`](FORMAT.md); when to use them, `Trailer` in [`TYPES.md`](TYPES.md). Each is a pure function of `t`: call it
in every `seek`. `from`, `dur` and `hits` are in seconds of the video.

| For | Call |
|---|---|
| a camera over planes at different distances | `layers` |
| a jolt on a beat | `push` |
| dust, fog, rain or sparks | `ambient` |
| a light going on or off, a tint | `light` |
| recorded footage | `clip` |

Order in `seek`: `scenes`, `show` and whatever else moves a scene or a drawing; then `clip`; then `layers`; then `push`.
`light` and `ambient` go anywhere.

## Calls

A selector stands for every element it finds.

- `kit.layers(t, world, [[from, dur, x, y, width], …], ease)`: `camera` with depth, same stops (the first is the start,
  `dur: 0` cuts), `ease` `kit.inOut`. `world` is an HTML element that is not `static`; each direct child is a layer: HTML
  or `<svg>`, `position: absolute`, with `data-depth` (above 0) and no `scale`, `translate` or `rotate` of its own. `1` is
  the subject, moving as with `camera`; larger is farther and moves less, smaller is nearer and moves more. On the whole
  frame everything is where it was drawn. Writes `transform` and `transform-origin` on each layer, replacing its own: a
  transform goes on an element inside. With `kit.show` on the scene, `y: 0`, or the edge shows.
- `kit.push(t, sel, hits, { amount: 0.04, dur: 0.4 })`: at each hit the element is `1 + amount` times larger at once and
  eases back in `dur`. `amount` from 0 to 0.08, `dur` 0.2 or more, `hits` in order and `dur` or more apart. For the world
  or a wrapper, HTML and `position: absolute` inside absolute scenes, never a layer; once per element. Writes `scale` and
  `translate`, so it has none of its own.
- `kit.light(t, sel, [[from, dur, opacity], …])`: writes `opacity`. The first stop is the value until the second one; each
  later one reaches its `opacity` (0 to 1) in `dur`, 0.35 or more, in order and without overlapping. `show` writes
  `opacity` too: on the same element, wrap it.
- `kit.ambient(t, canvas, kind, { amount: 0.5, wind: 0, color, seed: 1, from: 0, to: Infinity })`: `kind` is `dust`, `fog`,
  `rain` or `sparks`. `amount` 0 to 1; `wind` -1 (left) to 1 (right); `color` any CSS colour, each kind has its own.
  `wind` and `seed` stay fixed during a scene: changing one makes everything jump. One `<canvas>` per ambient,
  laid over the scene, with `width` and `height` in CSS (`inset: 0` does not stretch a canvas). Clears it, sets its pixels
  to that size and draws second `t`.
  - Nothing before `from` and from `to` on; it fades in and out over 0.5 s. Only `from: 0` (or less), the start of the
    video, has no fade in. In a scene that starts on a hard cut leave `from` at 0 and let `kit.scenes` hide the canvas:
    with `from` at the cut, the air appears after it. Likewise `to` at a cut fades it out before.
- `kit.clip(t, img, name, from, { hold: false })`: sets the `src` of an `<img>` to the frame of clip `name`, which starts at
  `from`, at 30 a second. Before `from`, and after the last frame unless `hold: true`, it sets `visibility: hidden`, keeping
  a frame in place so the box does not change. Give the `<img>` its size in CSS. `seek` stays synchronous: the engine waits
  for the file and calls it again.

## Attributes

| Attribute | On | Says |
|---|---|---|
| `data-depth="2"` | each direct child of a world | how far it is |
| `data-fill` | a layer | it covers the whole frame at every moment |
| `data-soft` | an image in a layer, or around it | it may be enlarged past 1.25 times its pixels |
| `data-over` | what paints over an `<img>`, or around it | on purpose: also an ambient canvas, even while it draws nothing |
| `data-trimmed="take"` | a text, with `data-read` | a wait of clip `take` is cut |

Text to be read stays outside what `layers` or `push` move, and after the ambient canvas in the HTML, or the canvas covers it.

## Footage, `video/clips.json`

```json
{ "take": { "file": "clips/take.mp4", "sha256": "…", "parts": [[0, 1.2], [3, 5.4]], "width": 960 } }
```

- `file` is a path from `video/`, inside it (no link out). Keep footage in `video/clips/`, out of git: add `<dir>/**/video/clips/`
  to `.gitignore` before copying it.
- `sha256`: `sha256sum <piece>/video/clips/take.mp4`.
- `parts`: `[start, end]` in seconds of the file, in order, not overlapping; they play one after another.
- `width` (optional, the footage's by default, never more): the widest the clip is shown at, in frame pixels. A wider one is
  slower and does not give identical pixels between renders.
- A name has letters, digits, `-` and `_`. The sound of the footage is not used.
- HDR is rejected: convert it to bt709. So is a file without a duration (a cut off or piped recording): remake it with
  `ffmpeg -i old -c copy new` and write its `sha256`.
- Frames are drawn out to `video/work/clips/`, again only if the file, `parts` or `width` change.

## Example

Two scenes and a cut on the beat: a lighthouse in three planes under fog, then footage with one wait cut out. `art/` is in
`video/`: `sky.png` 1920×1080, `tower.png` 200×600, `rocks.png` 530×65; the footage is 1280×720, 6 s, at `video/clips/take.mp4`.

`video/cuts.js`

```js
globalThis.CUTS = { dark: 0, lamp: 2.4, take: 4.8 };
```

`video/sound.json` (then ask for the music with `brief`)

```json
{
  "character": "Low drone, then a steady rhythm.",
  "cues": { "dark": "drone", "lamp": "first hit", "take": "the rhythm comes in" },
  "pulse": { "bpm": 100, "first": 0, "hits": ["lamp", "take"] }
}
```

`video/clips.json`, with the real `sha256`

```json
{ "take": { "file": "clips/take.mp4", "sha256": "…", "parts": [[0, 1.2], [3, 5.4]], "width": 960 } }
```

`video/index.html`

```html
<!doctype html>
<meta charset="utf-8">
<meta name="gw-size" content="1920x1080">
<style>
  body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; position: relative; background: #0b1020; color: #fff; font: 40px sans-serif; }
  .scene, #world, #world > *, #fog { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
  #world > #tower { left: 860px; top: 340px; width: 200px; height: 600px; }
  #world > #rocks { left: -100px; top: 900px; width: 2120px; height: 260px; }
  #tower img { width: 200px; height: 600px; }
  #lamp { position: absolute; left: 0; top: -60px; width: 200px; height: 200px; background: radial-gradient(#ffe9a8, transparent 70%); }
  #title, #notice { position: absolute; left: 120px; top: 80px; margin: 0; font-size: 150px; }
  #shot { position: absolute; left: 480px; top: 360px; width: 960px; height: 540px; }
</style>
<div class="scene" id="night">
  <div id="world">
    <img data-depth="8" data-fill src="art/sky.png" alt="">
    <div id="tower" data-depth="1"><img src="art/tower.png" alt=""><div id="lamp" data-over></div></div>
    <img id="rocks" data-depth="0.7" data-soft src="art/rocks.png" alt="">
  </div>
  <canvas id="fog" data-over></canvas>
  <p id="title" data-read data-over>The light is back</p>
</div>
<div class="scene" id="take">
  <img id="shot" alt="">
  <p id="notice" data-read data-trimmed="take">Wait cut</p>
</div>
<script src="cuts.js"></script>
<script>
window.video = {
  duration: 8.4,
  poster: 3,
  seek(t) {
    const { dark, lamp, take } = CUTS;
    kit.scenes(t, [['#night', dark, take], ['#take', take, 8.4]]);
    kit.clip(t, '#shot', 'take', take);
    kit.layers(t, '#world', [[0, 0, 0, 0, 1920], [dark, take, 200, 100, 1600]]);
    kit.push(t, '#world', [lamp]);
    kit.light(t, '#lamp', [[0, 0, 0], [lamp, 0.35, 1]]);
    kit.ambient(t, '#fog', 'fog', { amount: 0.6, wind: 0.3 });
  },
};
</script>
```

## What `check` rejects

The error names the function, element or mark. `layers` is judged at the seconds drawn: every 0.1 s in `check`, every frame
in `render`. The `push` is not counted.

| It fails when | Fix |
|---|---|
| a `data-fill` layer shows nothing: its clip has not started or is over, and no other `data-fill` layer of its world is in view | start the clip with the scene; cut before it ends, or `hold: true`. Also when another world covers it: hide it with `kit.scenes` |
| the frame shows past a `data-fill` layer | a larger layer, or keep still what holds the world (`show` with `y: 0`) |
| an image of `layers` is enlarged over 1.25 times its pixels (SVG files aside) | a larger file, or `data-soft` |
| `width / frame width + data-depth - 1` is 0.1 or less: the camera goes through the layer | a wider stop or a larger depth |
| the world or a layer is not set up as under `layers`, or `data-depth` or `data-fill` is not on a direct child | what the message says |
| `push` or `light` gets something outside the limits above | keep inside them: no shakes, no flashes |
| `ambient` gets an unknown kind, option or colour, a value out of range, or a canvas without CSS size or with another context | what the message says |
| `clip` has no `clips.json`, an unknown name or option, or not an `<img>` | what the message says |
| a clip's file is missing, is not the one of its `sha256`, ends before a part, or is narrower than `width` | copy it, or correct `clips.json` after looking at the file |
| a jump between parts is in view without its notice in the frame before and after it | a `data-trimmed` text that holds through the jump, visible, inside the frame, nothing opaque over it |
| a `data-trimmed` names no clip, has no `data-read` or no text | correct it |
| something paints over an `<img>` | `data-over`, or put it behind |
| a selector finds nothing, or a number is `NaN` or a negative duration | correct the call |

A hit off the pulse also fails: [`FORMAT.md`](FORMAT.md), `Sound script`.
