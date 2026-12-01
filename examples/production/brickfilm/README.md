# The Missing Bridge

![Animated preview of The Missing Bridge](preview.gif)

[Watch or download the 20-second MP4 with sound](example.mp4).

### Production excerpt

![Frames from an existing brickfilm](production-frames.jpg)

[Watch the six-second excerpt](production-excerpt.mp4). Observe how the wide shot holds the assembly in view, then cuts closer once the completed figure becomes the subject. Use that change in shot scale to introduce the payoff in your own cut. This excerpt preserves the original picture edit and omits audio.

**Brief.** An original brick-built courier comes to a gap, waits as a bridge slides into place, then crosses. The set, bridge and character are built in code from boxes and cylinders at real miniature scale (one scene unit = three 8 mm studs = 24 mm; Blender units are metres).

| Time | Frames (24 fps) | Camera and action |
| --- | --- | --- |
| 0-5 s | 1-120 | Wide establishing shot, slow push-in; the courier walks to the edge (cut lands mid-step at frame 121) |
| 5-10 s | 121-240 | Low 50 mm shot at the edge; the courier stops, looks down at the gap and turns his head toward a sound (cut lands while the plate starts to slide at 241) |
| 10-15 s | 241-360 | High 50 mm insert: the plate rises, glides over the gap, drops on the platforms (frame 313, a click and a bounce) and the camera jolts; the courier leans in (cut at 361 lands mid-step) |
| 15-20 s | 361-480 | Wide 35 mm shot panning with the courier across the plate; he hops and nods on the far platform (frame 461) and the shot holds |

## How it is made (and why)

- **Animation on twos.** Poses are keyed on odd frames only with constant interpolation, so the film has 240 distinct pictures at 24 fps (12 per second), the cadence of stop motion. Cameras use linear interpolation, so moves stay smooth.
- **Stride maths.** The leg swing amplitude is computed from the walking speed, `asin(speed * frames_per_contact / (2 * leg))`, so a planted foot does not slide. A step every 16 frames walking in, every 8 crossing.
- **Depth of field from the shot.** The f-stop of each camera is computed from the sharp zone it needs; focus follows the courier or the plate.
- **Light.** One hard key, a cool fill and a coloured back light, wattages in the 0.1-3 W range that real scale needs, polished table (roughness 0.30), bokeh discs behind the set, a dark world with light haze.
- **Sound from the animation.** `scene.py` writes `cues.json` (foot contacts, plate slide, seat frame, landing) and `render.py` builds room tone, soft footsteps, a whoosh, a seat thump with a click cascade and a landing thump from those frames. The effects-only track is compressed lightly and normalised, landing near -16 LUFS with the peak under -2 dBFS; with a voice, the voice sets the level.
- **Finish.** Letterboxed 2.39:1 on a 16:9 canvas, light vignette and grain added in post, captions in the lower bar.

## Render presets

| Preset | Size | Samples | Use |
| --- | --- | --- | --- |
| `draft` | 640x268 | 8 | look-dev; a few seconds per frame on a laptop CPU |
| `standard` | 1280x536 | 32 | review |
| `final` | 1920x804 | 100 | delivery; use a GPU |

```sh
python examples/production/render.py brickfilm --output renders/brickfilm --quality draft
python examples/production/render.py brickfilm --output renders/brickfilm --quality final --engine CYCLES
```

To look at a few frames only, run the scene directly:

```sh
blender --background --factory-startup --python examples/production/brickfilm/scene.py -- renders/look --quality draft --frames 121,241,361
blender --background --factory-startup --python examples/production/brickfilm/scene.py -- renders/look --no-render   # just scene.blend and cues.json
```

## Adapt it

1. Render with the command above. Open the generated `scene.blend` to inspect the courier rig, the bridge and the camera markers (cuts at frames 1, 121, 241 and 361).
2. Change colours and proportions in `PALETTE` and `Courier`; change shots in `build_cameras` (position, target, lens). When you change the length of a walk, change `TIMELINE`; every event is an odd frame so that it lands on a keyed pose.
3. Keep the plate seated before the first crossing pose, and check with a side camera that the parcel stays attached and the screen direction does not flip.
4. Edit the English captions in `project.json`, render into a new folder, and review frames 119/121, 239/241 and 359/361 (each cut should land on motion) before using the full edit.
5. Run the quality checks: `python tools/brickfilm-kit/check_frames.py renders/brickfilm/frames --first 1 --last 479 --step 2` and `python tools/brickfilm-kit/intersection_qa.py --blend renders/brickfilm/scene.blend --every 4 --ignore-group Table --ignore-group Bokeh`.

See [3D brick animation](../../../skills/lego-3d-animation/SKILL.md), [camera](../../../skills/lego-cinematic-camera/SKILL.md), [look](../../../skills/lego-cinematic-look/SKILL.md) and [multicamera editing](../../../skills/lego-dynamic-edit/SKILL.md) for a larger production.
