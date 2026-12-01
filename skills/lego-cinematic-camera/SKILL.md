---
name: lego-cinematic-camera
description: "Plan and program the camera for a brick-built 3D shot in Blender so every shot has a movement that means something: orbit, crane, dolly zoom, rack focus, overhead, push-in, whip pan and automatic multi-camera coverage, with the depth-of-field maths that stops miniature faces looking soft. Use when a brickfilm looks static or frontal, when a face is blurry, or before building any shot. For lighting use lego-cinematic-look; for cutting the coverage use lego-dynamic-edit."
---

# Camera for miniature brick animation

Rule: **every shot has a movement that means something, and the same movement is never used twice in a row.** The feedback that created this skill: a whole video had been frontal and static, which read as boring however good the models were.

## When to use / when not

- Use before building any shot, whenever a result feels flat, or when a face or product is soft.
- Sibling skills: [lego-cinematic-look](../lego-cinematic-look/SKILL.md) for light, bokeh and palettes; [lego-dynamic-edit](../lego-dynamic-edit/SKILL.md) to cut the cameras together; [lego-3d-animation](../lego-3d-animation/SKILL.md) for the pipeline. For a 2.5D parallax camera on illustrations see [depth-camera-2-5d](../depth-camera-2-5d/SKILL.md).

## Inputs and tools

- Blender camera data: lens, 36 mm sensor, `dof.aperture_fstop`, `dof.focus_object` or `focus_distance`, `aperture_blades = 7`, clip 0.002–5 m. Cameras are linear while the figures are on twos.
- [fstop_calc.py](../../tools/brickfilm-kit/fstop_calc.py) for the sharp-zone maths below.
- A scene scale of real metres (1 LDU = 0.4 mm). See the [pipeline reference](../lego-3d-animation/references/blender-pipeline.md) for a one-camera-per-shot helper with a timeline marker.
- Reference for cinematic grammar: [camera-cinematography](../../vendor/blender-skills/.claude/skills/camera-cinematography/SKILL.md) in the pinned blender-skills.

## 1. Vocabulary: what each move means (values at miniature scale)

| Move | Function | Use it when | Values that worked |
|---|---|---|---|
| Orbit | reveals volume, makes an object a hero | money, a vault or a trophy IS the topic | radius 0.09–0.11 m, height -0.012 (low angle), +-55 degrees, lens 32 |
| Crane | discovers: wide to detail | entering a place, arriving at the idea | from (-0.04, -0.30, 0.20) to 0.13 m from the target, lens 24–26 |
| Dolly zoom | surprise, vertigo, "how much?!" | a figure jumps, a piece of news hits | distance 0.085 -> 0.21 m while lens 35 -> 86 (lens x distance constant); needs a background farther than 10 cm or it does not show |
| Rack focus | moves attention from the thing to the person | cause -> effect | lens 75, camera 0.09–0.13 m, second focus on the FACE (5 mm in front of the centre) |
| Overhead | map, system, flows | circuits, networks, who pays whom | height 0.20 -> 0.17 m, rotate 40 degrees, lens 35 |
| Push-in | tension, intimacy | conclusion, question to the audience | 20 mm advance over 70 frames, shake 0.00007 |
| Whip pan | transition inside a shot | from one character to another, before to after | 4–6 frames between targets |
| Multi-camera | shows rhythm | newscast, interview, any shot with the main character | main + close-up + three-quarter low angle, same animation; the edit cuts between them |

Angle meaning: low = power or monument; high or overhead = system or smallness; eye level = empathy. Over-the-shoulder with the other character's shoulder blurred in the foreground for dialogue; fixed, wide, still frame for slapstick.

## 2. Focus: the cause of "it looks blurry"

At real scale the f-stop you know misleads. With f/2.8–11 at 8–15 cm only about 3 mm stays sharp and the whole face comes out soft. Compute the aperture so the sharp zone falls inside about 1.6 px of blur:

```python
p = 1.6 * 36 * d / (lens * 1920)   # size of 1.6 px at the focus plane (m); d = distance to focus plane (m)
A = p * d / half_depth             # aperture diameter (m); half_depth = half the zone that must stay sharp (m)
fstop = clamp(lens / (A * 1000), 2.8, 220)
```

- Face close-up: half_depth 0.0055 m. Full figure: 0.016 m. This gives f/50–150, the face sharp and the background in real bokeh. `python fstop_calc.py sharp --lens 85 --distance 0.105 --half-depth 0.0055` returns about f/120.
- Focus on the face (floor + about 0.0335 m), not the centre of the body. In a rack focus, put the second focus 5 mm in front of the target's centre.
- If you want a creamy background instead, use the blur-circle formula `c = f^2 / (N (s1 - f)) * |s2 - s1| / s2` (all metres, 36 mm sensor): a sharp face needs c <= 0.2 mm for +-5 mm of background; anchor medium shot 50 mm at 11 cm worked at f/16; a foreground 85 mm at 10 cm needs f/90; interior with a row 40 mm at 19 cm f/9; detail 32 mm at 8.5 cm f/8; impact shot 42 mm at 19 cm f/16.

## 3. Automatic coverage (main + close-up + low angle)

- **Close-up camera:** 85 mm at about 0.105 m from the head, fixed with a 6 % dolly. **Do not make it follow the head with a Copy Location constraint**: on twos it shakes (the "weird tremor" at the start of one version). Create it only if it can see the face: take the front of the head as (decal centre - head centre) and require a dot product above 0.45 with the direction to the camera; otherwise there is no close-up (you used to get the back of heads).
- **Three-quarter low angle:** 24 mm; try angles +-38/+-70/+-15 degrees and heights -0.022/-0.010/+0.012 m and keep the first with a clear line of sight.
- **Line of sight:** ray-cast camera -> face with three points AND back (face -> camera), because a camera inside a wall passes the way there. The character's own objects are not obstacles.
- Without a main character, orbit the main camera 32 degrees with lens x 1.5.
- **Scope crop:** side cameras render at 1920x804; the main camera at 1080p and is cropped in the edit with an adjustable vertical offset per shot.
- All cameras of a shot share the animation, so cutting between them at the same source time never jumps.

## 4. Real-scale rules

- A stud is 8 mm; a figure is about 40 mm tall with its face 31–36 mm above the floor.
- Hand-held shake 0.00004–0.00008 m; more looks like an earthquake. Jolt only on real impacts.
- A camera that follows the head with a constraint shakes on twos: use a fixed camera with a slow dolly.
- Overhead: figures that travel must not cross each other; keep the travel radius at most 0.45 x the agents' radius for 2x2 pieces.
- Culling: before placing each seat or stand of an instanced audience (five roles x two poses as collection instances: 600 seats cost almost nothing), remove whatever falls in front of any camera closer than its focus, whatever contains a camera, and anything under 1.6 cm from a character. One version had a stand covering a whole camera: a black shot.
- If you change staging (remove a split, move a row) re-check the distances of the extras.
- Multi-camera hygiene: delete old cameras and markers and clear your shot list before creating new ones; to render another camera on a farm use a small script that reassigns the camera on every marker.

## 5. Procedure

1. For each shot write one line: *what the viewer should feel* -> choose the move from the table.
2. Build the shot with a one-camera-per-shot helper (marker, per-frame keys, computed f-stop, shake) and run your clipping QA.
3. Look-dev the main and the coverage cameras at 400–640 px and 8–12 samples on 2–3 key frames (start, key moment, end); make one mosaic per shot.
4. Fix the typical problems before releasing:
   - head stuck to the bottom edge in short medium shots: lower the camera and its target by about 6 mm;
   - a tower leaves the frame: raise the target or widen the radius;
   - soft face: recompute the f-stop (section 2);
   - hand covers the face in a close-up: limit arm rotation to -55 degrees.
5. Write in the shot notes what happens at which frames, so the edit knows where to cut and where to place captions.

## Review criteria

- Subject not cut off or at the edge; no backs of heads; no camera inside geometry; no hollow props visible from the new angle.
- Focus plane on the face or the object; background bokeh round (not cat's-eye); no washed-out or burnt light.
- The shot has a move, and it is not the same move as the previous shot.
- Vertigo shots have a distant background; overhead shots have no crossing figures.
- The move preview at delivery cadence shows no jitter: shake amplitude within the limits above.

## Proven vs experimental

- **Proven in production:** f-stop computed from the sharp zone (the fix for "blurry" in a long series); fixed close-up instead of a constrained one; line-of-sight ray casts; the six move recipes were each rendered as library clips (orbit of money towers, crane to a vault, price vertigo, rack from coins to a cashier, overhead circular flow, multi-camera newscast).
- **Shipped but not judged in isolation:** the automatic three-quarter low-angle coverage and the crowd culling first appeared in a cut that was rejected for pacing and visual errors (splices, a hollow prop, a floating head); the renders were reused in the later edit that was approved. Nothing in the sources says the camera work itself was rejected, but treat the numbers as starting points.

## Worked example

Shot: a cashier counts coins, then the camera finds the customer. Move: rack focus (cause -> effect). Camera 75 mm at 0.11 m, focus A on the coin stack (f/64), 30 frames hold, then keyframe `focus_object` from the coins to an empty 5 mm in front of the customer's face over 8 frames. Compute f-stop for half_depth 0.008 m at d = 0.11 m. Look-dev frames at start, mid-rack and end; check both faces are sharp at the end and the stack is dissolved.
