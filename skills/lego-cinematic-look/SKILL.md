---
name: lego-cinematic-look
description: "Light and grade a brick-built 3D shot in Blender/Cycles so it stops looking flat, washed out, diorama-like or boring: near-black backgrounds, one hard side key plus a coloured back light, motivated practicals, bokeh, depth in three layers, exact wattages and emissions at miniature scale, ready-made dark sets and a table of symptoms and fixes. Use for any shot whose light looks wrong. For camera moves use lego-cinematic-camera; for grips, gags, backgrounds or the edit use the sibling lego skills."
---

# Cinematic look for brick-built 3D

Light and set design for miniature brickfilms rendered in Cycles. The goal is a dark, motivated image where plastic highlights, colour and bokeh do the work.

## When to use / when not

- Use when a shot looks flat, washed out, evenly lit, "like a toy diorama", or when a wall or background turns pale grey.
- Sibling skills: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md) (focus maths, moves), [lego-3d-animation](../lego-3d-animation/SKILL.md) (the base wattages and Cycles settings), [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md) (render queue), [lego-city-backgrounds](../lego-city-backgrounds/SKILL.md) (streets).
- Reference grammar in the pinned [lighting](../../vendor/blender-skills/.claude/skills/lighting/SKILL.md) and [rendering](../../vendor/blender-skills/.claude/skills/rendering/SKILL.md) skills.

## Inputs and tools

Blender 4.2+ Cycles; AgX view transform with the "Medium High Contrast" look; your scene script's light helper (aim at a target) and a palette dictionary. A scene scale of real metres: that is why wattages below are tiny. Review tools: [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py) and a before/after mosaic.

## What to copy from references (mechanisms only)

- Feature-film macro look: practical lights inside the frame, dark background with bokeh.
- Fan brickfilm masters of drama lighting: a hard side key, a coloured backlight, every colour with intent.
- A single strong source on a black background (space-drama look).
- A silhouette-cutting back light with LED practicals.
Never copy characters, sets or designs; take the lighting logic only.

## Rules

1. **The background is never close or light.** A wall 7 cm from the subject catches all the light and washes out. Put it 16–34 cm back, built of BLACK parts with dark grey accents. Dark grey as a base colour reads as light grey once lit; use it only as an accent.
2. **Turn off the day.** For interiors and night, sun strength 0 in the palette and a near-black world (0.003–0.006). A leftover street sun hits any background wall head-on.
3. **One hard side key + one coloured back light.** Key: a small area light at three-quarters from camera-left, high. Back light: behind the subject on the opposite side, in the theme colour. An optional second back light (`contra2`) from the other side and lower gives two tones.
4. **No lamp inside a vertical frame.** In 9:16 the frame is narrow: put the back light at side/behind/above `(0.75, 0.50, 0.50) x d`. With a side offset of 0.45 it ended up at the frame edge. Hide lights from the camera (`visible_camera = False`): in Blender 4+/5 lights with a size show up in the render.
5. **No haze when the back light is in frame.** Haze makes a big halo around every lamp. Use it only when the halo is the look.
6. **Depth in three layers:** blurred foreground (a shoulder, a lamp, a studio camera) in a corner, never over the face or the action; sharp subject; distant background with points of light.
7. **Visible practicals = emissive mesh + separate hidden lamp.** The emissive mesh is visible to the camera only (diffuse and shadow rays off); a hidden point or area light next to it provides the light. That avoids noise and burnt pools.
8. **Dark, polished surfaces** (black or brown cover, floor roughness about 0.22–0.30) reflect the practicals; white covers burn out under the key.
9. **A chroma screen must not light the scene:** emissive with diffuse and glossy visibility off, or the anchor turns green.
10. **Tell the look function who the subject is** when the camera's aim point is not on the face; otherwise the key points above the head.
11. **Balance temperatures:** warm on one side (lamps, sconces), cool on the other (big window, back light) fills the frame without raising exposure.
12. **Where light travels.** A SUN's direction is where the light travels to. For a back light behind a character who looks toward -Y, the Y component is negative; in one version the "back lights" hit from the front and everything came out flat.

## Values that worked

Scale all palette powers by `k = (d / 0.12) ** 1.5`, where d is the camera–subject distance in metres.

| Palette (mood) | exposure | sun | key (W, colour) | back light (W, colour) | extras |
|---|---|---|---|---|---|
| News desk | -0.35 | 0 | 0.50 warm (1, .80, .58) | 1.6 cyan (.30, .75, 1) | fill 0.20, no haze, set provides its own bokeh |
| Bank run (queue at night) | -0.3 | 0 | 0.14 cool (.75, .86, 1) | 1.1 amber (1, .60, .28) | fill 0.15, 14 warm bokeh with emission 1.0–2.2 |
| Bubble (finance mania) | -0.3 | 0.06 | 0.40 warm | 0.7 green (.20, 1, .45) | second back light 0.35 red, position (0.80, 0.45, 0.30), 60 bokeh |
| Seat of power | 0.0 | 0.06 | 0.45 | 1.4 red | with haze (looks good here) |
| Chain reaction | -0.45 | 0.08 | 0.30 | 1.0 blue | 40 amber bokeh |
| Map from above | -0.9 | 0.02 | 0.30 blue | none | no bokeh; the overhead edit needs gamma 1.9 |

- Area lights near the subject: 0.1–0.5 W at 3–6 cm; more than 0.9 W at that distance burns. At 15–20 cm they take 1.4–2.5 W.
- A POINT light is about three times weaker than an area light of the same power. Desk lamp pool: point 0.025 W at 8 mm from a cover. Wall sconce: point 0.012 W at 13 mm.
- Emission: monitors 1.3 (at 3.0 they go pastel), tubes 4.0, LEDs 5–14, lampshade 5, sconces 5, generic bokeh 2.5–6 (1.0–2.2 when they must keep colour).
- Colour sweeps on a black wall at 12 cm: area 0.9 W, size 0.05 (1.6 W on grey came out lavender).
- Soft bloom for faces: threshold 1.6, strength 0.12, streaks (4.0, 0.02, 2 rays), distortion -0.004, dispersion 0.006. Stronger bloom (0.85 / 0.34) made veils and flares.
- Night haze: world volume density 0.2 and anisotropy 0.6 shows beams; 0.035 for a thin street haze; a bounded box with density 0.05 when suns are present (a world volume switches the sun off in Cycles).
- Daylight "golden afternoon": dominant low warm sun with hard shadows, cool back light, weak cool fill, warm practicals, AgX medium-high contrast, shake 0.00005 in close-ups. "Hard midday" needs the fill raised to about 1.1 W or the face stays dark.

## Focus and bokeh

Blur diameter on the sensor `c = f^2 / (N (s1 - f)) * |s2 - s1| / s2` (metres, 36 mm sensor). Sharp face: c <= 0.2 mm for +-5 mm of background. Anchor medium shot 50 mm at 11 cm: f/16. Foreground 85 mm at 10 cm: f/90 (only big emissives such as monitors survive as bokeh, LEDs vanish). Interior with a row 40 mm at 19 cm: f/9. Detail 32 mm at 8.5 cm: f/8. Impact 42 mm at 19 cm: f/16. For a "everything on the face is sharp" close-up use the computed f-stop in the camera skill.

## Ready-made dark sets (design, not code)

- **Studio:** black wall at 34 cm, two colour sweeps (magenta bottom-left, blue top-right), 7 monitors, 2 vertical tubes, 26 LEDs (none behind the face).
- **Night bank:** polished floor, black wall at 16 cm with 8 sconces, 2 desk lamps, a cool big window on the right, a cool overhead 0.50 W at 15 cm over the stack, the cashier's face motivated by a lamp (area 0.10 W), blue back light on the queue 1.4 W.
- **Arena:** nearly black world, 4 spot cannons of 14 W at 0.20 m with smoke 0.55 in a box over the ring, washes 0.3 W on the stands, cyan and magenta rims 1.2 W; an enclosed venue so the diorama edge is never seen.
- **Workshop:** cool side window (1.3), warm spot lamp 3.2 W, background 0.05, haze 0.03 (haze 0.10 washes everything out).
- Put set changes behind a flag per camera format so the delivered horizontal shots are not touched when you fix the vertical ones.

## Symptoms and fixes

| Symptom | Cause | Fix |
|---|---|---|
| Flat, "diorama", boring | daytime sky, table edge in view, even light | near-black background, a big dark table, key + back light + bokeh |
| Blue or washed-out grey wall | wall at 7 cm + residual sun | black wall far away, sun 0 |
| "Dim" wall still light grey | dark grey base colour | black base, grey accents |
| Big green flare next to a tower | back light at the frame edge seen through haze | side >= 0.75, hide from camera, no haze |
| Pastel/lavender background | monitors at 3.0 and sweeps at 1.6 W | 1.3 and 0.9 W |
| White bokeh without colour, or huge balls | high emission, large radius | radius 0.8–2 mm x dist/d, emission 1.0–2.2 |
| Floor burnt | key fixed in watts with a far camera | power x (d/0.12)^1.5, exposure per palette |
| Back light does not cut the subject out | lamp ended up behind the wall | wall farther than 0.55 d behind the subject |
| A stack hides the cashier | camera aligned with both | camera on the opposite side, 30–40 degrees |
| Foreground lamp takes a third of the frame | 39 mm from the camera, inside the frame | move almost out of frame (only the glow at the edge) |
| Half the image black in a side shot | camera looks past the wall | cool emissive big window in the background (3 panels 32 x 80 mm at 29 cm, emission 0.45) + a cool area 0.6 W |
| White big window, washed cover | emission 1.4 and area 2.0 W | 0.45 and 0.6 W |
| Chroma green changed | no haze makes green saturate more | emission 1.25 and measure the colour in look-dev |

## Procedure

1. Edit the palette/light function, validate it parses, and rebuild from a clean path.
2. Build per clip (10–30 s) and look-dev 1–2 key frames at 16 samples, 540x960 (vertical) or 960x540, JPEG.
3. Make a BEFORE/NOW mosaic. Ask: wall washed out? anything burnt? face legible? lamps in frame? foreground covering anything?
4. Change one thing per symptom and save with a new suffix (r5b, r5c...). Maximum three rounds per request.
5. Before the final, rebuild the clips you did not touch that share the look function (including slow-motion cameras) and show the board to the decision maker before spending hours of render.

## Review criteria

- Histogram: blacks stay black, no clipped whites except emissives; skin/yellow parts stay yellow.
- The face reads at phone size; the key is visible as a one-sided shadow on the face.
- Backgrounds show round bokeh points, not flat grey.
- A moving preview (not only stills) shows no distracting reflections or flicker in the polished floor.
- Same palette on the clips that will be cut together.

## Proven vs experimental

- **Proven in production:** the base wattages and volume density (a reference short); black-wall rule, sun off, key + coloured back light, hide lights from camera, power scaling by distance, bloom values for faces, the symptom table (each row was a fix in a series of renders that fed an approved cut).
- **Experimental:** the exact palette table values were tuned on one series; use them as starting points. The "arena" and "studio" sets were rendered and used in a cut that was rejected for pacing, not for light.
- **Not verified:** any statement about colour on screens other than the tested ones.

## Worked example

A night bank shot looks pastel and flat. Replace the pale wall with a black wall at 16 cm, set the sun to 0 and the world to (0.004, 0.006, 0.012), put a cool area light 0.14 W x k at camera-left high, an amber back light 1.1 W x k behind-right, 14 warm bokeh discs (emission 1.0–2.2) in the far wall, make the floor roughness 0.25. Render frame 1 at 16 samples; if the floor burns, multiply every power by 0.7, not the exposure.
