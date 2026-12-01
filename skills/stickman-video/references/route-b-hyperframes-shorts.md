# Route B: silhouette vertical shorts in HyperFrames (HTML + SVG + a paused GSAP timeline)

Use for a series of 40 to 70 s vertical shorts with one fixed look. It was used for a dozen episodes (a survival-style series with a person you control, then an owner series), each with 1 to 3 revision rounds. Tools: `../../../vendor/hyperframes` (CLI: `npx hyperframes snapshot --at 0,3,8` for stills, `npx hyperframes render` for MP4), `../../../vendor/hyperframes-student-kit` skills `gsap` and `hyperframes-video-beats`, `../../../vendor/gsap-skills`.

## Format

- 1080x1920, 30 fps, 40 to 70 s, deterministic. One narrator in the language of the audience; emotional tags at the start of lines where the provider supports them.
- Rate about 2.4 to 2.9 words per second: about 115 to 125 words is about 48 s; 150 words about 52 s; 190 words about 64.5 s.
- Captions by word, at most 5 words per group, around y = 1262; never break a group on an article, preposition, possessive, auxiliary or "not". Burned captions are cut at the shot cut. Dialogue of a character: italic and warm white (not grey-blue, which loses contrast after a palette remap).

## Look ("premium silhouette")

- Monoline bone-white silhouettes (about #ECE6DA) over graphite (#0E1116 to #1A1F27), constant 16 px stroke, circle head, no mouth; eyes only in close-ups.
- "You" is the only figure with colour (for example an orange cap), in every shot. One accent per series (cyan, amber...). Red only for danger and on very few elements.
- Rim light by `feDropShadow` of the light colour; motivated light from screens or blinds; floor in perspective with a halo; a blurred foreground to fill the lower half.
- Fewer on-screen words: nothing that repeats the voice; UI screens show only what the story needs; a HUD in tiny spaced monospaced text without a box; the brand as a small object text or a tiny sign-off, never a big stamp; end card with a spaced small-caps line instead of a button, footer at least 26 px, above y = 1500 (the caption zone of the app).
- Cinema bars of 96 px; grade `noise=alls=6:allf=t,eq=contrast=1.05:saturation=0.97:gamma=0.98`.
- Dream versus reality: a `dreamwash` layer (dark red radial, multiply) during a nightmare or threat and a `realwash` (warm or cyan, soft-light) for the real day; repeat compositions as mirrors (a rejected badge versus a new badge).

## Kinetic toolbox (a small library written for the series)

`impact_frame` (one negative frame, only in silences), `color_block` (flat bone or dark red block; never sunburst rays), `speed_lines`, `smear`, `chroma_glitch` (only on the AI's screens or a "rewind"), `whip_pan`, `push_through`, `zoom_cut` (good for entering a UI node into the next card), `travel_cut`, `fg_wipe`, `hold` (total stillness before a hit), `dutch`, and a `check_words()` warning when a hit lands on a word.

Rules: vary the transition type, never two equal in a row; match cuts are hard cuts on a coincident shape with at most one frame of overlap, never dissolves (they look like ghost images); impact on waking: 1 negative frame plus 3 frames of a bone block (two white frames feel aggressive; with the invert filter the orange cap turns bone, so in close-ups of "You" use only the negative frame; a full-frame invisible rect is needed or the filter clips the figure).

## Structure

1. Hook in 0.5 s: a second-person situation plus a picture of danger; consequence first, then the question; open on the danger element at about 1.45 zoom (3 only if the detail reads alone), the first caption from frame 0, ease back out in under 1 s; the protagonist enters before 2.5 s; then a push from 1.0 to 1.16 to 1.24 with a dutch tilt and a secondary action (dense rain, a box that gives, a hesitating cursor).
2. A new image per sentence; each physical verb is visible.
3. Over-the-shoulder and detail shots for tension; real silence before the key moment.
4. Hero moment at 40 to 75 percent with a sound hit in a narrator silence.
5. Payoff with a held poster title; thesis sentence as a normal 54 px caption even with a poster above it.
6. Close with a cliffhanger and a follow card, with no dependence on "Part 2".

Script rules from the series: concrete skill saves the hero and the lesson appears inside the story, never as a lecture; no selling, prices, course dates or employment statistics without a source; a generic icon never a third-party logo; a note "fictional story made with AI".

## Build

1. Brief and script with tags; approval before spending voice credits; one piece at a time. A script over about 150 words: warn about voice cost.
2. Voice (single take, lock, alignment). Silences inserted at existing gaps.
3. Folder per piece: input, copy, project, review, exports, previews; credits file.
4. A generator script that assembles the HTML in parts (head and cuts, helpers, base defs, scenes, captions, animation, composition with sound). Cuts anchor to words with a helper `ws("word", "after")`; for repeated words anchor on the next word.
5. Stills with `npx hyperframes snapshot` at key times, a 1 fps sheet, strips of consecutive frames at every transition. Fix before rendering.
6. Render with the CLI at 30 fps, delivery quality: about 20 min per 55 to 68 s on a 2-core machine, about 45 min when four renders share it. Launch in a fully detached process (a background process tied to the shell was cancelled with "render cancelled: parent exited"). Do not overwrite `index.html` while rendering; sound-only changes go in the timeline file and the mix without a re-render.
7. Sound: CC0 effects plus synthesized fill (rain from filtered pink noise, alarm from 2.6 kHz beeps) plus a bed per cue; bed -9 dB with a high-pass at 60 Hz; sidechain threshold 0.004, ratio 20, release 300 ms; voice compressed 3:1; loudnorm I about -13.4 to -13.6 so the result measures -14.0; pad the voice to the video length; loop short beds. Ducking check: voice at least 8 dB over the bed on every word.

## Independent jury review (from the sixth piece on)

After the first render a different agent that did not make the piece judges it with ffmpeg only: a 1 fps sheet, strips of contiguous frames at every transition, full-resolution frames, LUFS, track durations and black detection. It returns a score and the top defects with timecodes and fixes in numbers. Scores moved from 5.5 to 6.5 on first renders to 7 to 8 after one correction round. Budget two rounds (each render about 20 min). Recurring critique that was deliberately not applied: "the lower half is empty / the blurred strip at the bottom" (it is the caption zone).

## Quality checklist

- Audio track lasts as long as the video (`ffprobe -show_entries stream=codec_type,duration`) and `blackdetect` is clean (a nearly black UI screen with no rows counts as black; show full content, a dimmed list behind and dotted slots that light when the voice names them).
- Movement: strips of contiguous frames at every transition, not isolated frames.
- Nothing floats: feet on the floor, shadows, monitors with a base on the desk; seated people drawn with a tall front desk (at least 150 px times scale).
- One action at a time; a teaching arm points at the screen, never at another head.
- Nothing important behind the captions or the HUD; arms and hands never cross the caption band (y 1240 to 1360): they enter from the side and leave the frame, with no fade.
- Holds over 1.5 s carry a secondary action; no empty screen over 0.2 s.
- The final twist is held clean at least 0.8 s, then a hard cut to the end card.
- A one-syllable key word in a silence ("No."): a large typographic hit (about 270 px, accent colour, at least 64 px margin from the edges), strong bass (about 0.85), a short shake; remove its caption (keep it in the subtitle file).
- Flashes in screen mode at 0.55 or less. Bubbles: the tail points to the speaker plus a mono label; give a dark character at night a backlight ellipse.
- Tears: a drop with a highlight of at least 60 px falling for 1.5 s, torso tremble plus or minus 4 degrees at about 7 Hz, head drops on the last word; the drop sits inside a `<g>` (GSAP `y` on a transformed `path` throws it to the corner).
- GSAP in SVG: `svgOrigin` for scaling; `immediateRender: false` in `fromTo`; never animate `x` or `y` on a `<g>` that has `transform="translate(...)"`, wrap it; avoid values like `1080.0px`; reveal text with `clipPath`; scrolling lists clipped to their screen.
- Several characters with dialogue: one pitch per character on the same take (for example ratios 0.90, 0.84 plus echo, 0.94 with `atempo = 1/r`) and exact-length padding on every processed span.

## Parallel production

Four pieces at once with helpers: launch each render in a call that returns immediately; run mix, grade and social version in a background script with a `.done` marker and unique output names per piece; use a private temp folder for the ducking measurement.
