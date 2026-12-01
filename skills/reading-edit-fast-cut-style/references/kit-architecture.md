# Rebuilding the production kit on your own engine

The original kit (about 3,000 lines of Python driving HyperFrames, Tesseract and ffmpeg) is not published. This note lists what it did so you can recreate each part, with the smallest data model that worked. Provided portable helpers: [text-behind-subject](../../../tools/text-behind-subject/), [match-cut-align](../../../tools/match-cut-align/), [damage_overlay.py](../../../tools/video-damage/damage_overlay.py), [finishing_pass.py](../../../tools/video-damage/finishing_pass.py), [plan_turn.py](../../../tools/essay-planner/plan_turn.py) (for finding phrase structure).

## Data model
One Python script per piece. Everything is frames at 30 fps; `T(f) = f/30`.

```
init(root, total_frames)
scene(id, a, b)                  # one sub-composition (or one frame range) per scene
seq([(frame, image), ...])       # stills, each stays until the next; 3 % slow scale drift over holds of >= 14 frames
burst(f0, images, per=3, tick=2) # match cut: `per` frames per image (number or list); a shutter click every `tick` images
vseq(f0, frames, fx)             # a video clip as an image sequence; fx(image, j) composes each frame
word(text, f, x, y, size, out, align, smear, style, color, transform)
fifo([...], out)                 # words that accumulate and leave first-in first-out, the last smeared
card(image, f, x, y, w, h, rot, out)
damage(f0, f1, heavy=(...), base=1, skip=.3)
marks = {cuts, mc, pop, emph, hard, dmg, native}   # in seconds; drives sound, the finishing pass and QA
finish() -> index + sub-compositions + marks.json
```

Rules the helpers enforced:
- **Cuts are hard.** An image is shown by switching opacity in 1 ms (`duration .001`, placed 4 ms before the frame time; a 1 ms tween exactly on a frame time lands one frame late). Any element that must be visible in a scene's first frame needs inline `opacity:1`.
- **Words** enter with `scale 1.06 -> 1` over 2 frames (1.16 made neighbouring words touch), leave with an opacity cut or a smear (`scaleX 2.6`, opacity 0, blur 16 px, 2 frames). Words outside the safe zone are collected in a `WARN` list: x 112-968, y 288-1320, right edge <= 900 below y = 1000. Perspective words go in a wrapper with `transform: perspective(1000px) rotateY(30deg) rotateZ(-8deg)` and `transform-origin: 0% 50%` (mirrored `100% 50%` on the right).
- **Damage** is one overlay frame per video frame, picked from a pre-rendered pool (10 frames of level 1-2, 6 of level 3), half flipped horizontally; in `screen` blend above the text. On each heavy hit displace the scene's words for two frames (`x +16, skewX 7deg`, then `x -11, skewX -5deg`, back on the third) and write the hit to `marks.dmg` for the static burst in the mix. GSAP does not interpolate `clip-path` numbers with padded zeros ("24.000%"); the lint rejects animating `letterSpacing` (split letters, animate `x`).
- **Memory.** A 40 s piece script held 0.8-1.7 GB. Free frame lists after each `vseq`, decode long clips in chunks, write video at 15 fps inside the 30 fps edit for long pieces (text and damage stay at 30), run snapshots and the render in a separate small process when several pieces run at once. A "check" that inlines every asset can die on a big piece: rely on the warn list and snapshot sheets then.
- Star-importing a module copies module globals as they were at import time; helpers in the piece script must read the module's current values.

## Geometry helpers
- Eyes (Haar cascades on a 900 px copy, eye pair constraints) and circles (`HoughCircles` ALT, `minDist` 200, `param1` 200, `param2` 0.9, radius 0.2-0.52 of the side on a 400 px copy) are detected once, written to a geometry file as fractions of the picture, and drawn on a contact sheet that you must look at. See [match_cut_align.py](../../../tools/match-cut-align/match_cut_align.py).
- Crops take (cx, cy, zoom) in picture fractions; "cut to a detail of the same painting" is a crop with zoom 1.5-2.1. Do not aim every detail at the eye: three critics called it a template; keep one.

## Native shots (text behind the subject)
1. Plate (graded JPG) + cut-out (RGBA) at the editor's working size (1296x2304 for 1080x1920 gives headroom for parallax).
2. Compose: plate, word with glow, cut-out 1-5 % larger, small words in front. In a layer editor each is a layer; in a script use `text_behind_subject.py` and `--layers-dir`.
3. Layer ranges in a layered editor must start and end on floor milliseconds (`int(t*1000)`); rounding up lets a frame of the layer below show through, and a layer that starts one frame late leaves a black frame.
4. Export only the native frame ranges (`--start-frame`, `--frame-count`); about 1 s per frame on two CPUs. The export dropped the last 3-4 frames of a range: pad by cloning the last frame (`tpad=stop_mode=clone`).
5. Splice with ffmpeg `trim=start_frame:end_frame` + `concat`, then one finishing pass over everything.
6. Effect parameters that worked: chromatic aberration base 0.12 with peaks 1.6 (1.5 as a base is already too much), glow threshold 78 and base 0.14, halation + grain + vignette on an adjustment layer. Do not use posterize-time: it delays a flash two frames and desyncs it from the hit.
7. A layered-editor build step that recreates its project folder wipes anything stored inside; keep review evidence elsewhere. Effect ids are unique across the whole composition, not per layer. Scale keyframes are separate `scaleX` / `scaleY`.

## Finishing
`finishing_pass.py` (one ffmpeg pass): split -> highlights only (`lutrgb` with `max(0,val-175)*3.2`) -> `gblur=sigma=26` -> `blend=screen` at 0.22; `rgbashift=rh=-1:bh=1` always and `rh=-6:bh=6` for 0.1 s on emphasised words and section starts; `eq=eval=frame:brightness=` flash decaying from 0.16 over 4 frames on section starts; `noise=alls=7:allf=t`; `vignette=angle=PI/11`; limiter on the mix (peaks about -3 dBFS); `-maxrate 10000k`.

## QA (automated, on the final MP4)
Decode at 108x192 and compute: frame count vs plan; mean luminance per frame (black = under 6); mean absolute difference between neighbouring frames (a planned cut with difference under 1.0 left no visible change; a run under 0.25 is a still stretch, report the longest); loudness (`loudnorm=print_format=summary` gives input integrated and true peak); a contact sheet with one frame every 15 frames (0.5 s) labelled with its time. Plus a sync sheet with a frame 0.2 s after each phrase start.

## Timing and cost (two CPUs)
Render of a 40 s piece about 3 min; native shot export about 1 s per frame (4 min per piece); finishing about 2 min. A first approach that exported everything through the editor cost about 65-75 minutes per piece (3.2 s per frame at 1080p); moving all montage into the HTML compositor and exporting only the three text-behind shots brought it to about 7 minutes. Review with filmstrips (about 0.4 s per frame) before exporting.

## Parallel production (a batch of pieces)
One agent per piece with the same brief; CPU work behind one lock (`flock`); nobody edits the shared kit while others run; each piece keeps its helpers in its own script; a shared clip catalogue avoids reusing a clip across pieces; the delivery reports the QA dictionary, scenes, match cuts, seconds of video, sources and rights notes.
