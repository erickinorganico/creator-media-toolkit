# stickman-rig

A tiny, portable stick-figure rig for scripted 2D animation. Pillow only (Python 3.10+). No brand, no assets.

What it demonstrates, in about 650 lines:

- **Two-bone IK for arms and legs** with an *elbow-flip guard*. The elbow always sits on the same side of the
  shoulder-to-hand line, so a vertical arm never "pops" between its two solutions.
- **Named hand targets** (`side_F`, `rest`, `chest`, `up`, `forward`, `waist`, `thigh`, `face`, `head_top`) computed from
  the current body pose. Targets can also be loose world pixels, and QA reports when they are out of reach.
- **Arc-blended gestures**: a hand moves between targets by interpolating angle and radius around the shoulder, not in a
  straight line, with a minimum radius.
- **Written walking**: one foot moves at a time, the planted foot never slides, and the last two steps settle into the rest stance.
- **Stateless `render(t)`**: the same `t` always yields the same image, so you can render any frame, in parallel, or resume.
- **A frame-by-frame QA** (`qa`) for the defects that the eye misses: hand and elbow jumps, elbow flips, reach above 1.0,
  foot slide, over-long strides, gestures shorter than 0.5 s, and frozen holds.

```text
stickman-rig/
  stickman_rig/rig.py      IK, named targets, arc blend, walker, drawing
  stickman_rig/scene.py    JSON scene -> pose(t) -> render(t); qa(); contact sheet
  scenes/demo.json         a walk-in, a hand on the thigh, a hand to the face, a raised hand
  tests/test_rig.py        15 unit tests (python -m unittest discover -s tests)
```

## Run

```sh
cd tools/stickman-rig
python -m stickman_rig --help
python -m stickman_rig init my-scene.json                  # copy the demo scene to edit
python -m stickman_rig qa my-scene.json                    # exits 1 when it finds issues
python -m stickman_rig sheet my-scene.json --out sheet.png --count 12
python -m stickman_rig render my-scene.json --out frames/  # PNG frames: f00000.png ...
python -m stickman_rig render my-scene.json --out frames/ --video out.mp4   # optional: needs ffmpeg
python -m unittest discover -s tests
```

## Scene file

All times are seconds; lean and head tilt are radians; the figure faces +x unless `figure.dir` is `-1`.

| Key | Meaning |
| --- | --- |
| `canvas`, `fps`, `duration`, `floor` | Frame size in pixels, frame rate, length, y of the floor line |
| `figure` | `scale`, `ink`, `accent` (chest dot, optional), `dir`, `line` |
| `hip_x0`, `walk` | Start x, then walk segments `{t0, t1, x0, x1, steps, first}`. `steps` = written steps. Keep `abs(x1-x0)/steps` under about 0.35 x leg length |
| `hip_x` | Keys `[[t, x, ease?]]` for a figure that does not walk |
| `lean`, `head_tilt`, `crouch` | Key tracks. `crouch` is a hip drop in scale-1 pixels (anticipation before a jump or a reaction) |
| `hand_F`, `hand_B` | Key tracks `[[t, target, ease?]]`. `target` is a name or `[x, y]` world pixels. The ease belongs to the segment that ends at that key: `smooth` (default), `lin`, `back` (overshoot, only where something should bounce) |
| `look_x`, `look_y`, `blinks` | Pupil direction in [-1, 1] (move the pupils before the head) and blink start times (0.14 s each) |
| `breath` | 1 = idle sway so held poses are not frozen; 0 = off |

Rules the QA enforces (scale-1 pixels per frame at 30 fps, change them in `Scene.qa(thresholds=...)`):
hand jump 70, elbow jump 55, reach ratio between 0.45 and 1.0 (best 0.45 to 0.97), gestures of at least 0.5 s,
planted-foot offset within 0.45 of the leg length, no elbow flips, no frozen stretch of 0.4 s or more.

## Use it as a library

```python
from stickman_rig import Scene, load_scene
sc = Scene(load_scene("my-scene.json"))
img = sc.render(1.25)          # PIL image, a pure function of t
sk = sc.rig.solve(sc.pose(1.25)); print(sk.reach)   # arm and leg reach ratios
```

To draw a prop, pass `prop=callable(draw, skeleton, ss)` to `draw_figure`: anchor it to `skeleton.hand_F` so the hand
stays on it, and draw it before the near arm when the hand must end up on top.

## Limits

This is a teaching rig, not the production kit. It has no face expressions beyond pupils and blinks, one outfit, side
view only, and no camera. Add a camera by wrapping `render(t)` (crop and scale a larger canvas), as described in the
`stickman-video` skill's camera reference. The numbers here (limb lengths, ratios, thresholds) come from a rig that shipped,
but this particular code was written for the toolkit and has been tested only through its own unit tests and the demo scene.
