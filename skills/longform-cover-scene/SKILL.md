---
name: longform-cover-scene
description: "Animate or rebuild by code a 16:9 scene of a long video with the cover character: beats from the real voice (or from estimated timings for a block with no voice yet), a profile staging on a floor line, written walking steps, arms with one task per moment, camera curves, silent-block timing with a phrase array, render in blocks and measurement. Gives the numbers (scale, reach, stride, zoom ranges, pause detection) and what not to do. Use when a long video needs scenes in the cover style, or when old scenes look flat or float. For the character rig use stickman-cover-character; for backgrounds use living-backgrounds-code; for the first iteration of a whole episode use stickman-video."
---

# Cover-led long-form scenes

Method approved on a pilot of 26 seconds (v2), meant for rebuilding long videos block by block: each scene is written from scratch, in the cover character's style, on the approved voice. The short vertical piece is `stickman-cover-short` (see `stickman-cover-character/references/cover-short-piece.md`); the rig and its measures are in `stickman-cover-character`; backgrounds in `living-backgrounds-code`.

## What not to do

- Do not patch the old animation with a camera layer or a pose layer on top (a version built that way was rejected). Rewrite each scene.
- Do not place characters by eye over painted backgrounds in perspective. There is always a floor line.
- Do not use generic turn-based gestures. Every arm has a written task at every moment.
- Do not re-do a whole long video before one pilot block is approved.

## Starting point

- Copy the approved pilot's project folder to `<piece>-bNN-vN-<date>` and change the scene. Do not rebuild the rig or the utilities.
- The rig module exposes `create()`, `pose(t, controls)`, `draw(ctx, P, {wardrobe})` and `key(t, [[t, v, 'back' | 'lin'], ...])`. The rig looks toward +x; mirror to look left.
- Canvas 1920x1080, 30 fps, `window.render(t)` with no state, `window.READY`.
- From the second block on, keep a **shared base**: the most recent block's folder always carries the newest version of everything (common helpers, the set's drawing module, the actor wrapper, a frame tool, a render script, a measuring script, a support-foot and reach tool). Copy it for the next block.
- Frame ranges per block come from the master timeline: block k covers `round(start * 30)` to `round(end * 30) - 1`.

## Flow per scene (one block of 20 to 30 s)

1. **Voice first.** Extract the approved audio of the block and measure its pauses: envelope of the 300 to 3000 Hz band every 50 ms, threshold at the 22nd percentile, pauses of at least 0.25 s (use a 20 ms envelope to split long sentences). Assign each script phrase to a span. Do not change voice, script or timings.
2. **Beat table.** Per phrase: what each character does, what each arm does, where they look, what the camera does. One clear action per phrase; what the voice says is seen.
3. **Staging.** Profile on the floor line `F` (890 in the pilot) at scale `S` = 0.8. Characters face each other; the one who acts is on the side that leaves the action free; furniture that hides someone (bar, table) is drawn after the character. Two standing characters need hips at least 200 px apart.
4. **Acting** through the `actor(t, o)` wrapper (below).
5. **Camera** with three curves `cx, cy, z` from `key()`; cuts are two keys 0.01 s apart.
6. **Test frames**: 16 spread over the block, then strips of every action (walk, hand-over, pick-up) and close-ups of every new pose.
7. **Render**: a frame script writes the MP4 (about 2.5 min for 26 s; about 4 min per block when rendered in two halves); mix with the approved voice.
8. **Measure**: 0 frozen frames; mean luma under 205; hard jumps coincide with cuts you wrote on purpose; support foot and arm reach within limits.
9. **Deliver** an MP4 to chat, a light copy under 25 MB, the code, the beat table and what is still weak.

## The `actor` wrapper

Write everything in world pixels and let the wrapper pass it to the rig: `{dir, hipX, drop, lean, tilt, A: {x, y}, B: {x, y}, hN: [x, y], hF: [x, y], f, px, py, lid, wide, mouth, wardrobe}`. It returns the real positions of the hands and the head so you can hang props. It also accepts a `pre` and `post` hook (draw accessories behind and in front, such as a helmet drawn with the outline and then filled).

Numbers at `S` = 0.8 (rescale if you change `S`):

| What | Value |
| --- | --- |
| Total height | 417 px; head radius 84, head centre 333 above the floor |
| Shoulder | 254 above the floor |
| Arm reach | 153 px from the shoulder; beyond it the arm is stiff |
| Planted foot relative to the hip | at most plus or minus 56 px horizontally |
| Rest feet | rear foot at +21 from the hip, front foot at -38 (toward where it looks) |
| Camera sizes | general 1.15 to 1.25 (never below 1.15), two characters 1.5 to 1.6, medium 1.7 to 1.9, detail 2.2 to 2.7, small insert 6 to 6.6 |
| Parallax layers | exterior 0.3, wall 0.85, action 1.0, foreground 1.25 |

## Walking

Written steps, not a generic cycle. The hip advances almost linearly between `t0` and `t1`; each step moves a single foot with elevation `sin(pi u) * 30` and lands 50 px ahead of where the hip will be; the other foot does not move in the world. A step is about 0.38 s. The last two steps land in the rest stance. The hip dips 10 px on weight transfer; the body leans 0.10 rad while walking. The `walk(t)` of the pilot takes `t0, t1, x0, x1, n` (an even `n` so both feet end in rest). A portable version with a QA for slide and stride is in `../../tools/stickman-rig`.

## Arms: one task per moment

- Rest: the far hand hangs near the hip (8 px behind, 114 above the floor); never elbows out by default.
- Holding: object at the chest, 70 px in front, 150 to 170 above the floor; the hand is drawn on top of the object's base.
- Offer and hand-over: both characters approach until both can reach the hand-over point (shoulder to point under 150 px); the object changes owner on an exact frame.
- Pointing: an open hand at least 28 px from the edge of the head, never across the face.
- Hand on the waist for the look to camera.
- Each change uses a smooth step of 0.4 to 0.5 s; the reacting character has an anticipation (crouch 12 px, 3 to 4 frames).

## Face

Pupils first, head 2 to 5 frames later. Look to camera: `f` to 0, lid 0.4, hold at least 0.6 s. Blinks come from an explicit list; none in the middle of a push to the face or on a key frame. A character who never looks up (someone on a phone) is also acting.

## Camera

Never a still frame: a slow push inside every shot. Alternate general, two-shot, medium and detail. Clamp `cx, cy` so you do not leave the world. A brief shake only at impacts.

## Blocks with no voice yet (approved text, voice pending)

Animate the block silent so it can be re-timed later:

- Split the text into short phrases (one per caption line) and estimate 2.5 words per second plus 0.25 to 0.4 s of pause. Write `const FR = [[a, b], ...]` with each phrase's span.
- Every cut, beat and text entry is computed from `FR`; no loose time. `DUR = frames / 30`. When the voice arrives replace `FR` only.
- `const SUBS = true` draws a guide caption of the active phrase (about 46 px, bottom, never covering action); turn it off in the final render. Save `timeline-<block>.json` with the text, `FR` and the frames.
- **Opening**: the question on screen and something moving from frame 0; no veils that wash the image.
- **Comparison graph**: made of objects from the topic, escalating until it leaves the frame.
- **Two-camp fight**: split screen, one colour and one character per camp that acts out the insult it receives; at the end the two phrases to type as labels readable for 2 s or more.
- The last frame of a new block must cut cleanly to the first frame of the approved block that follows: look at that frame before starting.
- Lists of "what people said": documented items only; nothing invented on screen.
- No real people, third-party characters or logos: names go as plain text on objects of the place.
- Several agents at once: each in its own new folder, never editing shared files; delete frames and chunks as soon as they are encoded.

## Dynamic level that was approved

A first very dynamic cut (19 to 22 shots per block, whips, punch-ins, inserts, character cards, counters, split screen, labels, flashes) was judged too much, mainly in text blocks. The approved level: no cards, boxes, counters, markers or titles; 0 to 2 small onomatopoeia per block (none in sad scenes); 12 to 15 shots per block with cuts on the voice; trade montage inserts; at most 1 or 2 whips and 1 or 2 punch-ins; impacts only on the main hit.

## Review before showing

The reviewers' three criteria for each shot: (A) the action reads; (B) the body occupies a believable place; (C) no shot repeats what a previous one said. Typical findings: a standing pair repeated for 48 to 60 s; the bicycle through the legs; heads stacked; the arms rigid on a bar like paws and unclear whether the character is behind or on the bar; a seated body squatting in front of the sofa; a character who sticks his head up behind a bench with the same framing about ten times; a hand covering the object of the gag; a cup covering the face or the chest emblem; a garment hidden by the near arm; a blink on the exact frame of a push-in.

## Known code errors

- When clipping with `clip()`, call `beginPath()` for the clip before drawing the figure path, or the whole rectangle fills.
- Strides longer than leg reach: check plus or minus 56 px.
- A browser install without network: use a system Chrome with `executable_path` and the `--allow-file-access-from-files` flag.
- When uploading files to a remote computer, use a new file name per version and at most 25 MB; encode the light copy with crf 28 to 29 (grain weighs a lot).

## Proven vs experimental

| Item | Status |
| --- | --- |
| Method on a 26 s pilot (v2) | **Proven**: the producer called it "much better" than v1 (grey and flat) and asked for skills to repeat it |
| All 24 blocks of a 10-minute video as first versions, then a toned-down v2 of everything | **Experimental**: delivered; the full video v2 was awaiting review when written |
| Applying it to the other three long videos | **Not verified**: a review found repetition and body-placement defects in them first |

## Worked example (generic)

Block 03 (26 s, 780 frames): the narrator says in 3 phrases that a customer never finds her name spelled right. Pause detection yields spans [0.4, 3.9], [4.6, 11.0], [11.7, 25.2]. The server wipes the wrong name from the order board (arm task: wipe with the cloth, 70 px in front, 160 above the floor), writes it again (pen at chest height), and the customer, in profile on the right at `F = 890`, looks at her phone and never looks up. The camera goes general 1.18, then a 1.8 medium on the board at 11.7 s with a 0.01 s cut, then a 2.4 detail of the pen. Render in two halves (about 4 min), measure: 0 frozen frames, max luma 171, support foot 49 px.
