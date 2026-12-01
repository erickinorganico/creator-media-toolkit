---
name: living-backgrounds-code
description: "Draw by code the background of an animated scene so it reads as a place with light and life instead of a flat grey plate: where the set comes from, a three-colour palette plus neutrals, five light rules (time of day, one motivated source, entering light, cool penumbra, colour bath), at least six independent moving elements with stateless sin or modulo timing, a four-layer parallax table, finishing (engraving hatch, grain, vignette) and a pass/fail check. Use when a coded 2D scene looks flat or boring, or before building a new set for the cover-character scenes. For moving the camera over painted plates with depth maps use depth-camera-2-5d; for the characters use stickman-cover-character."
---

# Living backgrounds by code

A producer rejected a first background in greys ("flat and boring") and approved the second pass ("much better") after the changes below. The reference was a 26 s café scene with functions for the exterior, wall, floor, lamp, dust, ambience and foreground. Use it as a recipe, not as a look to copy.

## When to use, when not

Use when drawing a scene background by code, or fixing one that feels flat. Do not use the painted set image as the plate: it has no floor line and flattens characters. Redraw it by code from the composition of the painted set (windows, furniture, door, time of day). For photographs or illustrations with parallax from depth maps see `depth-camera-2-5d`.

## Inputs and tools

A canvas `render(t)` with no state (`longform-cover-scene` or `stickman-video`); a composition reference for the place; a palette decision. Python or JS, no external assets needed. Check with a render of 8 frames spread over the shot and a luma measurement (`stickman-video` render QA).

## Palette

- Characters: ink and paper, with their outline. They are never tinted.
- An **accent** for the story (the shadow that disobeys, the neon, the tablecloths).
- **Amber** for light (lamps, candles, lit windows, sun).
- A **material colour** of the place (tile, plants, coffee machine): a muted teal worked in the reference.
- Warm neutrals for walls and floors; muted violets for distance and penumbra.
- Three colours plus the neutrals. If you add a fourth, remove one.

## Light (what changes a scene most)

1. **Time of day outside**: a sky gradient (violet to pink to amber at dusk), sun or moon with halo, a backlit city whose windows flicker.
2. **One main source inside**, with a visible beam, a pool of light on the floor and the wall, and a slight flicker `0.92 + 0.08 * sin(13 t) * sin(3.1 t)`.
3. **Entering light**: tilted patches on the floor for each window, with a breathing brightness.
4. **Cool penumbra** on the side opposite the source, broken by small sources (candles, neon).
5. **Colour bath** at the end of the action layer: a warm radial `soft-light` under the source, a pinkish `soft-light` on the window side, a violet `multiply` at the dark edge.
6. Shadows obey the source. Only a shadow that is part of the story may break the rule, and it carries an accent border (a dotted accent outline says where the shadow "should" fall).

## Life: at least six things moving

All with `sin` or modulo of `t`, no state, spread over layers:

- Exterior: drifting clouds, birds, a vehicle crossing, people walking in silhouette.
- Wall: a ceiling fan, hanging plants swaying, a flickering sign, steam or smoke.
- Action layer: a swaying lamp, floating dust that lights up when it crosses the beam (about 70 motes).
- Foreground: leaves moving.

Movements are slow, small and away from the faces. Nothing competes with the acting.

## Layers and depth

| Layer | Parallax | Content |
| --- | --- | --- |
| Exterior | 0.3 | sky, city, street |
| Wall | 0.85 | wall, windows, back furniture, a sign |
| Action | 1.0 | floor, shadows, characters, props, dust, colour bath |
| Foreground | 1.25 | bar, plants; dark and blurred (about 7 px), with one lit edge |

Floor: a checker or boards in perspective toward a vanishing point, plus vertical reflections under windows. Engraving hatch (diagonal lines at 6 to 7 percent) over wall and floor keeps the cover's feel. Fixed grain at 7 percent and a violet vignette at the end.

Placement: every character stands on a floor line; furniture that hides someone is drawn after the character; no character is placed by eye over a perspective painting.

## Review (pass or fail)

- [ ] Eight spread frames at full size: the eye reads the character first and the background second.
- [ ] Mean luma under 205 and no washed zones.
- [ ] What moves outside is visible in the wide shot; if it is too small, enlarge or bring it closer.
- [ ] High elements (signs) are not cut by the edge in close-ups (decide if acceptable).
- [ ] At most three hues beyond the neutrals.
- [ ] At least six independent moving elements; all driven by `t`.
- [ ] State what stayed weak in the delivery.

## Proven vs experimental

| Item | Status |
| --- | --- |
| The v1 to v2 change (greys, no light vs three colours, light rules, moving things, layers) | **Proven**: approved as the reference by the producer on a 26 s pilot |
| Reuse of the same recipe on all sets of a 10-minute video | **Experimental**: new sets (sidewalk with blackboard, rooftop, park, terminal, platform) were written block by block and delivered as first versions |
| Impact on viewing metrics | **Not verified** |

## Worked example (generic)

Corner shop at dusk. Exterior: sky gradient violet to amber, a bus crossing every 14 s (modulo of `t`), lit windows flickering with a hash of the window index. Wall: a fan with period 2.2 s, a sign blinking with soft noise. Action: a lamp swinging 3 degrees with period 4 s and 70 dust motes lighting up in its beam; the lamp flicker above. Foreground: a blurred plant leaf at 1.25 parallax. Palette: accent magenta for the tablecloth, amber light, teal tile; the rest warm greys and violet shadow. Eight frames pass the luma check at max 171.
