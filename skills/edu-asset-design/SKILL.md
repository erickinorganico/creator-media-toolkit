---
name: edu-asset-design
description: "Design a new original piece for a 2D educational cartoon (an object, plush, creature or environment) in the series' hand-drawn style, drawn by code and reusable: look in the asset library first, apply the originality rule, match outline weight, flat fills and palette roles, scale it against a reference prop, integrate it with episode hooks, review at phone size, and promote it into the library with parameters and a header comment. Use when a script flags NEW ART; do not use to redraw protected characters."
---

# Educational animation assets (original, code-drawn, reusable)

Called from the script stage when a line is marked `[NEW ART]`, or from direction when a shot needs an object the kit cannot draw. Only needed if the new piece changes the story; otherwise reuse.

## When to use / when not

- Use: a new object, plush, creature, backdrop, or special scene element for a vertical 2D episode in a fixed style.
- Do not use: reproducing any character, design or prop that belongs to someone else (see rule 2); photoreal or 3D assets ([character-3d-animation](../character-3d-animation/SKILL.md)).

## Inputs and tools

- The series' asset library file (a module that exports reusable drawers, e.g. jar, plush chess piece, eyes-in-darkness, forest with lantern, painted stone, flash and blackout) and the crayon-drawing helpers.
- The style sheet: outline range, palette roles, prop scale reference.
- A stills tool or a small script that renders 3-4 times of the shot with the piece.

## Procedure

1. **Search the library first** and reuse what exists; do not redraw it. Typical library items: a glass jar, a plush chess king, eyes in the dark, an autumn forest with lantern, a painted stone with a hat, screen flash/blackout, plus the crayon drawings.
2. **Originality rule (non-negotiable).**
   - Do not reproduce characters or designs with rights (series, films, games, mascots, brands), **not redrawn in the channel's style, not with minor changes** of color, hat or gender, even if the user supplies the image.
   - If the request points to one, design **your own piece that does the story job**, with the changes the user asked for, and say so.
   - Generic pieces are fine: a chess piece, a stone, a jar, a lantern, a forest.
3. **Define what the asset must teach**: which poses or states it needs (closed/open, intact/broken, on/off) and how big it appears on screen (the smallest planned size).
4. **Match the style** (parameters for your series; the numbers are the source series' defaults at 1080x1920):
   - *Outline:* dark and warm (not pure black), 5-7 px at scale 1, rounded corners.
   - *Fill:* flat with one soft shadow. In crayon scenes use hatching for shading.
   - *Palette by role:* wall/cream, table/tan, a red, a gold, a blue, a green; a seasonal set (ochre, rust, mustard) for special scenes. Keep the palette in one file.
   - *Prop faces:* embroidered or painted (two dots and a smile); blink via the shared blink function with a phase offset per prop; **never lips or a voice**.
   - *Scale on the table:* a plush is as big as the reference plush (about 118x184 px box), base at y about 1506, centered at x about 537.
   - *No manipulating hands:* objects float, slide or fall.
5. **Build it as code**: a function `(ctx, t, params)` with position and scale parameters, no hidden state, deterministic (same t = same drawing). Name anchors (base point, top, pivot) and keep stroke weights constant under scale.
6. **Integrate:**
   - On the table: the episode's prop hook; if it replaces the usual prop, also hide that prop.
   - In special scenes: draw inside the scene's overlay in world coordinates.
   - Motion: falls with an ease-in and a squash on settle (`bump`), with the matching sound in the cue sheet (thud, clink or generated).
7. **Review** with the stills tool at 3-4 times: size, legibility on a phone, does not cover faces or captions; render at the smallest planned size.
8. **Close:** if the piece can return, move it into the library with position and scale parameters, document it in the file header, export it in the library object, and copy the new library version to the engine folder. Note it in the continuity ledger.

## Montage / rhythm and sound design

An asset is introduced in a **detail shot** at least 1 s before it matters (prepare the payoff). Give every asset action a cue: fall = thud, glass = clink, light = warm-on swell. See [edu-episode-produce](../edu-episode-produce/SKILL.md).

## Review criteria

| Check | Pass when |
| --- | --- |
| Originality | The piece cannot be mistaken for a protected design; the request's story job is done |
| Style | Outline weight, palette and shading match neighboring pieces at the same zoom |
| Legible | Reads at 1/4 size on a phone; contrast against the backdrop is clear |
| Deterministic | Two renders at the same t are identical |
| Reuse | Parameters for position/scale; header comment; exported |

## Proven vs experimental

- **Proven in production:** reuse-first library; code-drawn originals integrated with episode hooks (a jar, plush king, forest and stone shipped in one produced episode); the originality rule applied after a request to redraw a protected design.
- **Experimental:** the exact numbers (outline 5-7 px, plush box) are one series' values; adopt as defaults only.
- **Not verified:** automated style-matching; this skill has no tool.

## Worked example (invented)

Script flags `[NEW ART] a plush owl that falls off the shelf`. Search: no owl. Design an original round owl from 3 ellipses and 2 triangles, warm 6 px outline, flat tan fill with one shadow, embroidered dot eyes, base y 1506. Falls with ease-in, squash 0.9 on settle, cue `thud` at the contact frame. Stills at 3 times; legible at phone size. Promote it to the library as `plushOwl(x, scale)`.
