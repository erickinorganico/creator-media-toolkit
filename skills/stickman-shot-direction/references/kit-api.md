# Direction kit API (reference)

The kit wraps the engine's `figure()` and adds helpers. It does not change the rig. It loads after the engine files and before the episode's shots. Drawing is in 16:9 world coordinates; the graphics helpers use screen coordinates after `ctx.setTransform(1,0,0,1,0,0)`.

| Tool | Purpose |
| --- | --- |
| `W('phrase', after?)`, `WE('phrase')` | Start and end seconds of a phrase (voice offset already added); throw if missing |
| `B.bN` | Start of beat N from the skeleton; default anchor of each shot |
| `POSE.*` (21 added) | `explain think shrug offer crossed facepalm wave index open carry slump crouch sitBack sitLaugh sitReach cheerBent cheerSit headScratch pockets shy neck` |
| Relaxed arms (automatic) | An arm extended forward with no contact becomes a bent-elbow gesture with a slow sway. Disable with `raw: true` or a pose carrying `_ik` |
| `agarre(pose, o, 'F'\|'B', [x, y])` / `armTo` | Two-bone IK: the hand reaches a world target with a bent elbow |
| `alcance(o, side, target, maxK = .82, maxLean = 20)` | Moves the body in x and leans the torso until the hand arrives at about 80 percent extension |
| `camara(ctx, t, t0, t1, {a, b, e, d, hh})` | Camera lands from `a` to `b` over the shot: `[cx, cy, zoom, rot deg]`, ease, delay, hand-held amplitude |
| `tono(ctx, name)` | Palette per scene. `frio noche atardecer calido casa dia oro oficina recuerdo` (cold, night, sunset, warm, home, day, gold, office, memory) |
| `pozo(ctx, x, y, r, dark = .45)` | Pool of light that directs the eye (screen space) |
| `velo`, `tinte`, `primerPlano`, `contacto` | Veil, tint (`soft-light` by default), blurred foreground silhouette, contact shadow |
| `sello(ctx, text, t, t0, t1)` | Place and time stamp, bottom-left (top in vertical); types at about 34 characters per second |
| `etiqueta(ctx, text, x, y, t, t0, {rosa, strike, dx, dy, t1})` | Diegetic label with leader line; accent colour for what did not happen; `strike` crosses out at that second |
| `trazo(ctx, pts, k, color, w, dash)` | A line that draws itself; returns its tip |
| `habla(t, t0, t1)` | Mouth open amount 0 to 1 while a word sounds |
| `transicion(t0, 'dip'\|'whip'\|'dissolve', d)` | Registered and applied after the main loop |

## Closing card

One closing shot: the question phrase in italic serif; the line draws and splits (about 0.9 s); the logotype appears; the handle appears; optionally the next episode's question.

## Brand text rules used by the kit

- Subtitle groups: up to 6 words, cut at pauses over 0.4 s or at punctuation; key words in the accent colour (edit the list per episode).
- Fonts: serif italic for phrases, sans for subtitles, mono for dates and stamps. Keep each font file with the project and wait for it before `READY`.
