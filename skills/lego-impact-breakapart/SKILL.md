---
name: lego-impact-breakapart
description: Use this in 3D LEGO animation (Blender) when something hits a minifig or model and it breaks apart into pieces that fly, fall and bounce, or when a thrown piece has to pass through a table, floor or character without clipping.
---

# LEGO break-apart on impact

Recipe for "something hits it and it falls apart" LEGO style, on twos, with nothing passing through anything. Code in `pi_lib.py`: `_vuelo_pieza()` and `_desarma()`; full example in `pi_politica_domino` (vertical variants). For lighting use `lego-cinematic-look`; for holding objects, `lego-grip-contact`.

## Idea

1. **Visible cause**: whatever launches the projectile really touches it (the last domino leans on the table edge and reaches the cup).
2. **Projectile in a clean arc**: it goes up, spins one turn and stops on the target's surface, not at its center.
3. **Surprise**: the minifig changes pose 3 animation frames (6 timeline frames) before the hit.
4. **Break-apart**: on the impact frame the minifig stops rendering and a loose copy of each piece appears in the same place; each copy flies to its own floor cell, bounces twice and ends up lying flat.
5. **Sound**: every event is stored in `MAN['eventos']` (`golpe` (hit), `desarme` (break-apart), `click` per piece when it touches the floor and on the bounce) and the key frames in `MAN['desarme']`. In the edit: a dull thud + a rain of LEGO clicks at impact and soft clicks as they land.

## Rules

- **Everything on odd frames.** Rendering on twos outputs only odd frames; a key on an even frame shows up one frame late.
- **Measure, do not assume.** Each flight pose is applied, measured with `world_bbox` and, if the lowest point ends up below the floor, the piece is raised. The origin of an LDraw piece is not at its center.
- **Floor = top of the studs**, not the plate: `8 * SC + 0.0017` over a base of plates.
- **Rest lying flat.** The final rotation is ±90° about a horizontal axis plus full turns and a free spin in Z; a piece standing on its edge looks fake.
- **One cell per piece.** An 18 mm grid in X and 16 mm in Y with ±1 mm of randomness (4 x 3 cells plus 2 behind where the minifig was, for 10 pieces and the projectile). With 13 x 14 mm the pieces overlapped. The cell is reached with the center of the piece's box, not its origin.
- **Cells go inside the frame and inside the base.** Compute the visible width at the depth of the cell closest to the camera (half width = distance × 10.125 / focal) and leave a 10 mm margin for the piece's length.
- **The projectile stops 11 mm from the center of the head** (radius of head and hair plus radius of the cup) and 2 mm above its center.
- **A surprise pose that does not get in the way**: arms at −75° (hands forward, below the trajectory). With the arms up, the arm sits right where the projectile hits.
- **Only for the cameras that asked for it**: behind `_vert()` if the horizontal ones are already delivered.

## Recipe in code

```python
piso = 8 * SC + 0.0017; rnd = random.Random(13)
sorpresa = dict(armR=-75, armL=-75, nod=1, head=...)
E._aplicar(fig, sorpresa, fig['pos'])                 # pose without keying, to measure the head
cab = centro de world_bbox(fig['P']['head'])
# projectile: 6 poses (f_sale … f_sale+10), 14 mm arc, one turn about the axis perpendicular to the flight
# after the impact: _vuelo_pieza(taza, f_imp, 10, celda, 0.010, rnd, piso)
sueltas, toca, quieto = _desarma(fig, f_imp, sorpresa, celdas, rnd, piso)
```

- `_desarma` copies each child mesh of the root (`o.copy()`, `animation_data_clear()`, no parent, `matrix_world` of the pose), shows it from `f_imp` with `aparece()` and hides the minifig with `fig_visible(fig, 1, f_imp)`.
- `_vuelo_pieza(o, f0, dur, destino, h, rnd, piso, giros, bote)`: parabola of `dur` frames (10–14), extra height `h` (16–30 mm), `giros` (spins) 1–2, bounces of 4 mm and 1.2 mm; returns (frame at which it touches the floor, frame at which it is still).
- Before changing the `rotation_mode` of a piece placed with `BK.apoyar`, save `matrix_world` and reassign it: changing the mode does not convert the rotation.

## Timings that worked (24 fps, twos)

| Moment | Frame |
|---|---|
| The domino finishes falling and touches the cup | 118 |
| The cup leaves | 119 |
| Hands forward (surprise) | 123 |
| Impact and break-apart | 129 |
| Pieces touch the floor | 139–143 |
| Everything still | 151 |

In ×3 slow motion each frame is worth triple (impact at 387). In the Short, the 3.4 s slow motion with the impact at 1.5 s works as a twist.

## Slow motion

`_v(..., 3, ...)` switches everything to LINEAR; visibility (`hide_render`) must stay CONSTANT. Interpolated, the minifig and its loose copies are visible at the same time for two frames.

## Errors and fixes

| Symptom | Cause | Fix |
|---|---|---|
| The cup goes through the table and the floor | `vuela()` with a fixed displacement and a blind fall | arc with a measured destination and floor from `world_bbox` |
| "The idea is not understood" | the cup only fell; nobody received the blow | the hit has a consequence: break-apart |
| The last domino goes through the table | it fell 90° with the table in the way | it falls 56° and leans on the edge; the cup within its reach |
| Double pieces in slow motion | interpolated `hide_render` | CONSTANT on that curve |
| Pieces overlapping when they land | 13 x 14 mm grid | 18 x 16 mm |
| The torso is cut at the frame edge | extreme cell with a 50 mm focal length | open to 42 mm and leave a 10 mm margin on the edge cell |

## Camera that worked (9:16)

42 mm, f/16, at 19 cm, z = 0.057, looking at z = 0.026 between the table and the minifig: the minifig fills ~25 % of the height, with air above for the arc and floor below for the pieces. In the far high-angle shot of the chain the break-apart reads as a dot in the background; the shot that tells it is this one.

## Review

Lookdev of 4–10 frames around the hit (departure, mid-flight, impact, +2, +6, floor, still) on the normal camera and the slow one; look for clipping with the table, floor and between pieces, and that no piece leaves the frame before landing.
