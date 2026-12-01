---
name: lego-impact-breakapart
description: "Animate 'something hits it and it falls apart' for brick-built figures and models in Blender: a visible cause, a projectile on a measured arc, a surprise pose before the hit, a burst into loose pieces that fly to their own floor cells, bounce twice and rest flat, all on twos with nothing passing through the floor, table or each other. Includes a tested break-apart module that emits sound events. Also covers slow motion and framing. Use for impacts, explosions of bricks and thrown pieces."
---

# Break-apart on impact

A recipe for the brick version of a hit: the figure does not get hurt, it comes apart, and the pieces behave like plastic on a table. Everything is on twos and nothing passes through anything.

## When to use / when not

- Use when a thrown object, a falling domino, a stamp or a collision hits a figure or a model and it should burst into pieces, or when a flying piece must land on a table, floor or character without clipping.
- Not for the humour structure around it ([lego-brickfilm-humor](../lego-brickfilm-humor/SKILL.md)), nor for holding things ([lego-grip-contact](../lego-grip-contact/SKILL.md)). Light and bokeh: [lego-cinematic-look](../lego-cinematic-look/SKILL.md). Camera: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md).

## Inputs and tools

- A figure or model built from separate mesh objects under one root, posed and keyed up to the impact; a floor height; the projectile with its start frame.
- [break_apart.py](../../tools/brickfilm-kit/break_apart.py): bursts the pieces (loose copies, hidden originals, grid cells, parabola, two bounces, rest flat on the measured floor, sound events). [intersection_qa.py](../../tools/brickfilm-kit/intersection_qa.py) to catch clipping afterwards; [frames_to_cues.py](../../tools/brickfilm-kit/frames_to_cues.py) and [mix_cues.py](../../tools/brickfilm-kit/mix_cues.py) for the sound.

## The idea in five steps

1. **Visible cause:** whatever launches the projectile really touches it (the last domino leans on the table edge and reaches the cup). No invisible forces.
2. **Projectile on a clean arc:** it rises, spins one turn and stops on the surface of the target, not at its centre. The stop point is about 11 mm from the centre of a head (head and hair radius plus the cup radius) and 2 mm above its centre.
3. **Surprise:** the figure changes pose 3 animation frames (6 timeline frames) before the hit. Use arms at -75 degrees (hands forward and under the trajectory); with the arms up they sit exactly where the projectile arrives.
4. **Break-apart:** on the impact frame the figure stops rendering and a loose copy of every piece appears where it was; each copy flies to its own floor cell, bounces twice (4 mm and 1.2 mm) and ends lying flat.
5. **Sound:** every event is stored: `hit`, `break`, a `click` for each piece when it touches the floor and a softer one on the bounce. In the edit: one dull thud, a rain of clicks at impact, soft clicks as they land.

## Rules

- **Everything on odd frames.** Rendering on twos outputs only odd frames; a key on an even frame appears one frame late.
- **Measure, do not assume.** Apply each flight pose, measure the world box, and raise the piece if its lowest point is under the floor. The origin of a brick part is not its centre; reach the cell with the centre of the piece's box.
- **Floor = top of the studs**, not the plate, when the base has studs: `8 mm * scale + 0.0017` over a base of plates.
- **Rest lying flat.** Final rotation is a multiple of 90 degrees about horizontal axes plus a free spin about Z; a piece standing on its edge looks fake. The module picks the orientation with the lowest box.
- **One cell per piece.** An 18 mm by 16 mm grid with +-1 mm of randomness (4 x 3 cells plus 2 behind the original position, for 10 pieces and the projectile). A 13 x 14 mm grid made pieces overlap on landing.
- **Cells stay inside the frame and inside the base.** Compute the visible width at the depth of the nearest cell (half width = distance x 10.125 / focal length in mm, for a 36 mm sensor) and leave 10 mm for the length of a piece.
- **Only for the cameras that asked for it:** if the horizontal cameras are already delivered, do the vertical variants separately.
- Changing the `rotation_mode` of a piece placed earlier does not convert its rotation: save `matrix_world`, change the mode, reassign.
- Use CONSTANT interpolation for visibility (`hide_render`); with an interpolated curve the figure and its copies are both visible for two frames.

## Procedure

1. Key the figure to the impact frame (odd). Key the projectile: six poses from its departure to 10 frames after, a 14 mm arc, one turn about the axis perpendicular to the flight; it ends on the target surface.
2. Burst the figure:

```python
from break_apart import break_apart
report = break_apart(figure_root, impact_frame=129, floor_z=floor, seed=13,
                     cell=(0.018, 0.016), flight_frames=12, lift=0.02, hit_from=(-1, 0, 0))
```
   `report["events"]` lists the sound events by frame; `report["all_still"]` is the frame at which everything is at rest.
3. Throw the projectile's own pieces (the cup, the domino) with the same function by treating them as a one-object root, or key them by hand; they use the same arc, the same bounces and the same floor measurement.
4. Run the overlap QA over the window (`--frames 129-161 --every 2`) with the floor in `--ignore-group`.
5. Look-dev 4-10 frames around the hit on the normal camera and the slow one: departure, mid-flight, impact, +2, +6, floor, still. Look for clipping with the table, floor and between pieces, and that nothing leaves the frame before it lands.
6. Export the events to cues ([frames_to_cues.py](../../tools/brickfilm-kit/frames_to_cues.py)) and mix.

## Timings that worked (24 fps, twos)

| Moment | Frame |
|---|---|
| The last domino finishes falling and touches the cup | 118 |
| The cup leaves | 119 |
| Hands forward (surprise) | 123 |
| Impact and break-apart | 129 |
| Pieces touch the floor | 139-143 |
| Everything still | 151 |

Slow motion x3: every frame is worth three (impact at 387). In a vertical short, 3.4 s of slow motion with the impact at 1.5 s works as a twist. Switch the pose curves to LINEAR for slow motion; keep visibility CONSTANT.

## Camera that worked (9:16)

42 mm, f/16, at 19 cm, z = 0.057, looking at z = 0.026 between the table and the figure: the figure fills about 25 % of the height, with air above for the arc and floor below for the pieces. In a far high-angle shot of the chain the break-apart reads as a dot: the shot that tells it is this one.

## Errors and fixes

| Symptom | Cause | Fix |
|---|---|---|
| The cup goes through the table and the floor | a fixed displacement and a blind fall | an arc with a measured destination and a floor from the world box |
| "The idea is not understood" | the cup only fell; nobody received the blow | the hit has a consequence: the break-apart |
| The last domino goes through the table | it fell 90 degrees with the table in the way | it falls 56 degrees and leans on the edge; the cup is within its reach |
| Double pieces in slow motion | interpolated `hide_render` | CONSTANT on that curve |
| Pieces overlap when they land | 13 x 14 mm grid | 18 x 16 mm |
| The torso is cut at the frame edge | extreme cell with a 50 mm lens | open to 42 mm and keep a 10 mm margin on the edge cell |

## Review criteria

No piece below or floating above the floor at rest; no overlap between landed pieces; every piece lands inside the frame; the hit has a visible cause and a sound; the surprise pose reads before the hit; the slow-motion version has no doubled pieces.

## Proven vs experimental

- **Proven:** the five steps, the grid sizes, the arm pose, the timings table and the camera (a production episode with a domino chain and a cup).
- **Tested here:** `break_apart.py` on the example courier at frame 241 (17 pieces: every piece rests exactly on the floor in a check of the world boxes, originals hidden from the impact, copies hidden before it, 36 sound events; look at the frames before trusting the layout). Not tested: LDraw-imported figures with hundreds of parts, the slow-motion re-key, pieces thrown into other pieces.
- The module spreads pieces on a simple grid sorted along the hit direction; for a figure with 10 pieces a hand-authored cell map still looks better.

## Worked example

On the example scene (courier, platforms, bridge) a break-apart at frame 241 looks like this:

```python
import sys; sys.path.insert(0, "tools/brickfilm-kit")
import bpy
from break_apart import break_apart
bpy.ops.wm.open_mainfile(filepath="scene.blend")
report = break_apart(bpy.data.objects["Courier rig"], impact_frame=241, floor_z=0.14 * 0.024,
                     cell=(0.009, 0.008), flight_frames=12, lift=0.012, bounces=(0.002, 0.0006))
print(report["all_still"], report["cells"])      # 261 17
```
The figure is whole at frame 239, a burst of boxes at 247, and a pile of pieces lying flat at 255 and 271. (The floor here is the stud tops of the platform, so a few pieces sit on studs; for a real shot choose cells over open plate.)
