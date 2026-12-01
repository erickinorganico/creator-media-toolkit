# Camera, light, color, graphics, transitions

## Camera per shot

Each shot has its own framing and its own movement: `camera(ctx, t, t0, t1, {a: [cx, cy, zoom, rotDeg], b: [...], ease, delay, handheld})` moves from `a` to `b` along the shot; handheld adds a subtle raised-hand feel. The camera lands; it does not bounce. A sudden zoom is reserved for 1 or 2 moments per episode.

Vary the size: wide, medium, close, insert, over-the-shoulder, overhead (CCTV-like), macro insert of the key object (the envelope, the watch), crane pulling back for "on another scale", an establishing tracking shot. Use visual rhymes: repeat a framing in act II so the change is noticeable (the same corner at age 12 and 22; the shutter that comes down at night and goes up by day).

Zooms for the 16:9 scenes of a long video with a cover character (world of 1920x1080): general 1.15 to 1.25 (never below 1.15 or the figures look small), two figures 1.5 to 1.6, medium 1.7 to 1.9, detail 2.2 to 2.7, small insert 6 to 6.6. Cuts are two keys 0.01 s apart. A brief shake only on impacts.

## Light and color: the split is also temperature

- Cold, grey, one practical light and a pool of light on the focus of attention (`tone('cold' | 'night')`, `pool(x, y, r, darkness .45)`) for what happened.
- Warm (morning, home lamp, golden outdoors: `'warm' | 'home' | 'gold'`) for what did not happen.
- Memories: desaturated, with a 0.3 s fade in and out; never a hard cut.
- Depth: `foreground()` (blurred silhouette at the edge, 10 px blur, alpha 0.92), `contact()` shadow at the feet, `veil()` to dim the background.
- Tone presets are `soft-light`, `multiply` and `saturation` fills with alphas between 0.08 and 0.38 over the finished frame.
- One accent colour per frame.

## Integrated graphics (no banners)

- Never captions at the top such as "HYPOTHETICAL SCENARIO". Subtitles go at the bottom.
- Place and time stamp in a monospaced font, bottom-left (top in vertical because the bottom has subtitles): a thin grey line, a bone-coloured node, text that types at about 34 characters per second.
- Diegetic labels with a leader line: grey for what happened, accent for what did not; a strike-through that is drawn on the exact word.
- A brand line that draws itself resolves abstract ideas (a straight grey line and an accent branch rising for "economy"). Avoid generic boxed labels like "INVESTMENT / JOBS", lightning bolts and confetti.
- Large text: one- or two-word hits only; italic serif for phrases.

## Transitions

| Transition | When | Notes |
| --- | --- | --- |
| Hard cut | Default | Cut on the first frame of the anchor word |
| Dip to black | Time jump ("months pass", "you are twenty-two") | 0.7 s |
| Whip | Change of place with energy | Average about 25 copies along the path with alpha 1/(i+1). Seven translucent copies read as "low frame rate" |
| Dissolve | Only between aligned framings (same centre and scale) | Between two misaligned globes it looked like ghosts |
| Match cut | A form that coincides | Hard cut with at most one frame of overlap; never a dissolve |
| Flash | Impact only | Peak 45 percent in screen mode, bone tint (never pure white), plus or minus 0.12 s, mean luma under 205 |

Rule: one transition per 8 to 10 cuts. A memory entered with a hard cut and an iris that revealed nothing (because the exterior changed colour at the same time) were both rejected.

## Strobing

Flickering lights produced 8 one-frame flashes in one episode. Use smooth noise flicker, not on/off; keep any flash at or below 0.55 alpha and at or below 0.2 s.

## Backgrounds

Redraw the set by code from the composition of an existing painted set (window, furniture, door, time of day); do not use the painted image directly, because it has no floor line and flattens the characters. Palette of three colours plus neutrals, the light rules, at least six independent moving things and the layer table are in `living-backgrounds-code`.
