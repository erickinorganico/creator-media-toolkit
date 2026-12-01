# Route A engine: how a stateless stickman episode is built

## The one rule

`window.render(t)` draws the complete frame at second `t` and keeps no state: the same `t` always gives the same image. No loose `Math.random()` (use a seeded hash or noise), no variables that accumulate between frames, no timers. This is what allows parallel rendering, resuming, reviewing any instant without making a video, and anchoring everything to the voice.

A page with a single `<canvas>`; Playwright opens it, calls `render(frame / 30)` per frame and hands the pixels to ffmpeg. The page also exposes `window.DUR` (seconds) and `window.READY` (set only after fonts have loaded: `await document.fonts.load(...)`; otherwise the first frames render with a fallback font).

## World and formats

- **World**: 1920x1080, everything drawn in 16:9 coordinates.
- **Vertical (`?v=1`)**: a window of the world, 800x1000, centred on a per-shot `vx` (a number or a function of `t`: follow the ball, the speaker) and scaled x1.35 inside a 1080x1920 canvas, starting at y = 300. Subtitles occupy roughly y 1440 to 1560 of the canvas: put nothing important there. Full-screen graphics (tables, long figures, a fork diagram) need their own coordinates for vertical (`V ? a : b`), because the vertical window sees only about 800 px of world height.
- **Chrome**: 16:9 has 138 px cinema bars, subtitles in the lower bar; 9:16 has bands with the blurred scene, an episode title in italic serif at the top, large subtitles and a thin progress bar.
- **Query switches**: `?v=1` vertical, `?clean=1` no chrome, `?noui=1` no chrome and no titles (for thumbnails).
- **Camera borders**: with zoom `z` keep the camera centre between `960/z` and `1920 - 960/z`, otherwise a black strip appears at the world edge.

## Timing from the voice

- Per-word timings `[{text, start, end}]` become a `WORDS` array in a JS file.
- The voice enters `VO = 0.5` s after the start, in the engine and in the mix. Duration: `DUR = VO + last_word.end + 3.7` (the close needs about 3.7 s to breathe).
- **Anchors**: `W('exact phrase', after)` returns the start of the phrase with `VO` already added; `WE()` returns the end. If the phrase is missing the call throws `no anchor: ...`, so you learn before rendering. A repeated phrase ("what if it did?", names, numbers) takes the first occurrence unless you pass `after` or a longer phrase.
- Shots use anchors (`T.name`), never loose seconds. If the voice changes, the whole episode re-flows.
- Numbers are written out in words in the script so the voice reads them and the alignment matches.

## Shots

```js
S(B.b10, (ctx, t) => {            // a shot that starts at beat 10
  camara(ctx, t, B.b10, B.b11, { a: [980, 600, 1.0], b: [960, 585, 1.08] });  // camera lands, no bounce
  drawRoom(ctx, t);
  const o = { x: 860, y: 900, s: 1.55, dir: 1, t, seed: 7 };
  figure(ctx, { ...o, pose: agarre({ ...POSE.stand, lean: 9 }, o, 'F', [1060, 742]), face: 'sad' });
  contacto(ctx, 860, 905, 90);                       // contact shadow
  ctx.setTransform(1, 0, 0, 1, 0, 0);                // back to screen space
  tono(ctx, 'frio'); pozo(ctx, 960, 620, 430, .45);  // tone and light pool in screen space
}, 940);                                             // vx: centre of the vertical framing
```

- One idea per shot. Cut on the anchor word, not after it.
- `figure(ctx, {x, y, s, dir, pose, face, t, shirt, ...})`: angles are 0 = down, 90 = forward, 180 = up; the elbow's plus sign is natural flexion; 15 expressions (neutral, smile, happy, laugh, shout, cheer, shock, scared, determined, angry, sad, cry, smug, closed, tender).
- Two figures never cross: cut to a reverse angle instead.
- Pitfalls that cost real time: the helper that looks up anchors must not shadow the canvas-width constant; a jump helper that returns an object (`{y, sq, crouch}`) must be unpacked (`hop(...).y`) or the figure vanishes (NaN) without a probe error; pitch or stadium helpers carry default signage text that must be set to the story's place; a replay helper tied to one episode must not be copied to new ones.

## Skeleton and animatic

`skeleton` reads the word timings and writes:

- `beats.js`: `BEATS = [{id, t0, t1, text, suggested_shot}]` and `B.b1, B.b2...` start times. Sentences are split at commas or pauses of 0.3 s or more into 2 to 5 s pieces; a beat longer than 5 s is flagged.
- `animatic.js`: a placeholder card (text, suggested shot, time) for every beat that has no shot yet. Writing `S(B.bN, ...)` removes its card by itself, so the episode can always be viewed in full and `probe`, `snap` and the render work from day one.
- `storyboard.md`: a table to fill per beat: place and time, shot size (wide, medium, close, insert, over-the-shoulder, overhead, POV), the character action as a verb, light and tone (cold or warm), sound of the action.

Render the animatic with the voice (about 6 min for a 5:46 episode) and approve the pacing before animating.

## Reviewing without rendering

- `probe`: step through every 0.1 s and list the instants that throw. Run it in 16:9 and in 9:16. A JS error at second 170 discovered after 40 minutes of rendering is the costliest bug.
- `snap`: a contact sheet of frames (one every N seconds, or a list of times), 12 to 30 frames per sheet; add the vertical flag. Look for overlaps, hidden faces, unreadable texts, accents outside the palette. Read the sheet; do not assume it.

## Project layout (suggested)

```text
episode/
  episode.json            status, voice file, durations
  script/ voice-script.txt
  audio/ master-mix.flac  (lossless; once approved, picture-only changes reuse it)
  project/ index.html src/ (core, char, env, words, shots...) assets/ audio_episode.py timeline.json
  review/ storyboard.md review-vN.md voice-words.json contact sheets
  out/ 16x9.mp4 9x16.mp4 *-light.mp4 fragments/ covers/ copy/ qa.json timings.json
```

Write long files atomically (to `.tmp`, then rename) and never overwrite a raw render another process is reading: a concatenation that was overwritten while fragments were cut produced "moov atom not found".
