---
name: lego-3d-animation
description: "Build a short brick-built (LDraw / minifigure-style) 3D animation in Blender with Python only, from script to delivered MP4. Covers real miniature scale, LDraw parts and figures, animated face decals, animation on twos at 24 fps, perspective lenses with depth of field, motivated low-wattage light, look-dev then final render, sound and letterboxed post. Use it as the master guide for a brickfilm; pick the sibling skills for camera, look, grips, impacts, gags, city backgrounds, a clip library, the multi-camera edit, the graphics layer or the render machine."
---

# Brick-built 3D animation in Blender, made with code

A 10–20 s brickfilm made entirely by scripts: Python places every part and every keyframe, Blender renders, ffmpeg finishes. No video AI is involved. Everything is reproducible from a project folder, so a second person (or agent) can rebuild any shot.

## When to use / when not

- Use for original brick-style figures, sets and gags rendered as 3D with a stop-motion feel (animation on twos, macro depth of field, plastic highlights).
- Sibling skills, read them at the step named below:
  - lighting that looks flat or washed out: [lego-cinematic-look](../lego-cinematic-look/SKILL.md)
  - camera moves and focus: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md)
  - a figure holds or hands over an object: [lego-grip-contact](../lego-grip-contact/SKILL.md)
  - something hits a figure and it falls apart: [lego-impact-breakapart](../lego-impact-breakapart/SKILL.md)
  - writing the gag: [lego-brickfilm-humor](../lego-brickfilm-humor/SKILL.md)
  - streets and skylines behind the action: [lego-city-backgrounds](../lego-city-backgrounds/SKILL.md)
  - reusable clips for many videos: [lego-asset-library](../lego-asset-library/SKILL.md)
  - cutting many renders into one video: [lego-dynamic-edit](../lego-dynamic-edit/SKILL.md), then [lego-cinematic-finishing](../lego-cinematic-finishing/SKILL.md)
  - long renders on another machine: [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md)
- Not for 2D drawn animation or a realistic human character; see [character-3d-animation](../character-3d-animation/SKILL.md) for that.
- Respect trademarks: use original figures, original sets, no third-party characters, logos or boxed-set designs. LDraw parts are community-licensed (check the library's license and credit it).

## Inputs and tools

| Need | Tool | Notes |
|---|---|---|
| 3D and render | Blender 4.2+ (developed against 5.x) | The `bpy` module (`pip install bpy`) also works for building scenes and for cheap CPU tests. Do not render finals on a 2-CPU machine (about 200 s per frame at 1920x804, Cycles). |
| Parts | LDraw library + the [ImportLDraw add-on](../../vendor/import-ldraw) (GPL-2.0, keep it a separate install) | Use the full library once; or the community mirror if the official site is blocked. |
| Rig and animation hints | [blender-skills](../../vendor/blender-skills) `rigging`, `animation`, `camera-cinematography`, `lighting`, `rendering`; `stop-motion-craft-style` for the handmade feel | Third-party skills, read them for Blender recipes. |
| Optional | [blender-mcp](../../vendor/blender-mcp) to drive a running Blender | Experimental here; long renders still go in background mode. |
| Faces, QA, post | Python 3.10+, Pillow, numpy, ffmpeg | See [tools/brickfilm-kit](../../tools/brickfilm-kit) (contact sheet, frame checker, f-stop calculator, twos post, mixer) and [tools/folder-render-farm](../../tools/folder-render-farm). |
| Sound | [barty sound-effects](../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md) (CC0 kit), [earshot](../../vendor/earshot) | Prefer recorded effects over beeps. |

Read [references/scale-and-ldraw.md](references/scale-and-ldraw.md) before you build the first part, and [references/blender-pipeline.md](references/blender-pipeline.md) before you write the scene script.

## The numbers that make it look like plastic miniatures

- **Real scale.** 1 LDU = 0.4 mm; Blender units are metres. Depth of field, light falloff and volume then behave like a macro photo.
- **24 fps, animation on twos.** Poses change only on odd frames (1, 3, 5...) with constant interpolation; cameras stay linear. Render only the odd frames; post repeats each one to reach 24 fps.
- **Lenses 26–100 mm on a 36 mm sensor, 7-blade aperture, f-stops from f/7 to f/14 at normal sizes.** At 8–15 cm from a 4 cm figure a normal f-stop leaves only millimetres sharp; compute the f-stop for the sharp zone you need (see the camera skill).
- **Lights are tenths of a watt.** At this scale, area lights go from 0.1 to 3 W; more than about 3 W washes colour out under AgX (pink or burnt yellow). A distant "moon" spot can be 55 W.
- **Picture format 2.39:1.** Render 1920x804 (look-dev 960x402, cheap tests 25 % or 12 %), then letterbox to 1080p in post.
- **Cycles:** 100–128 samples final, 48 for look-dev, adaptive threshold 0.025, OpenImageDenoise, bounces 8 (diffuse 3, glossy 4), no caustics, indirect clamp 6, AgX with the "Medium High Contrast" look.

## Procedure

0. **Check the environment.** Blender launches from a terminal (a sandboxed store build may refuse to be started by another program: use the portable build), `ffmpeg`/`ffprobe` respond, Python has numpy and Pillow, LDraw is found. Settle all of that before any creative work.
1. **Write the shot script** (template in [references/shot-script.md](references/shot-script.md)). 4–7 shots for 15–20 s; each with frame range at 24 fps, lens, framing, action, face, key sound. Know what is visible in each shot before modelling, so you build detail only where the camera looks. Timing rules: anticipation 4–6 frames, action 8–14, settle 4; a facial expression lasts at least 8 frames; a blink is 2 frames every 2–3 s; every shot lasts 1–4.5 s; cut on movement or right after an impact, never on a still pose. Total duration = animation + any end card (1.6 s).
2. **Parts.** Write `.ldr` files by script (one type-1 line per part: colour, position, 3x3 matrix, part). Use the validated figure assembly in the scale reference. Objects built piece by piece (a robot, a tower) also get a `.json` with group, pivot and name per piece.
3. **Faces.** Printed heads have one expression. Use the plain head part plus a cylindrical decal and an expression atlas; key which cell is visible. Eyes at +-17.5 degrees from centre (about 66 px in a 512 px cell covering +-68 degrees); an earlier version used 120 px and the eyes looked too far apart, which cost a partial re-render. Compare against the printed reference head before rendering ([references/minifig-rig-and-faces.md](references/minifig-rig-and-faces.md)).
4. **Build the scene in one script, always in this order:** new empty scene -> import -> rig and face -> extra set -> lights and world -> animation -> FX -> cameras (one per shot, with a marker) -> apply twos -> Cycles settings -> compositor -> save. A build takes seconds; run it every time. Keep seeds fixed so a rebuild is identical.
5. **Animate** with curves per channel (head turn +-25, nod, arm -70 forward / -160 up, hand twist +-30–40, leg step -18/+10, hop 0.002–0.006 m). Limit head `nod` to about +-2 degrees on a stiff-neck figure: at 8–14 degrees the neck passes through the face in close-ups. Acting comes from the whole body: an idea gets raised eyebrows, a small hop; a laugh an oscillating nod.
6. **Assemble-by-pieces beats** (the best brick idea): bottom to top, one piece every ~2.6 frames: anticipation shake 6 frames -> arc with 1–2 turns over 14 frames, ease-out -> float ~7 mm above -> land in 4 frames with a half-millimetre bounce. Add a click per piece (see sound).
7. **Look-dev before any final.** Render 6–12 key frames (one or two per shot, plus faces and impacts) at 960x402, 48 samples. Build a contact sheet ([contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py)) and review it with the checklist below. This is the cheapest step for raising quality. On a CPU-only cloud box: `--percent 12 --samples 8` is enough for composition, not for light.
8. **Final render.** Odd frames only, 1920x804, 100 samples (about 15 s per frame on a mid-range desktop GPU; 210 frames about an hour). Jobs must be resumable (skip frames that exist). Put the frames you will review first in a list. For a remote GPU box use [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md). Partial re-render for a fix: change only what is needed, rebuild (the build is deterministic), work out which frames are affected (project the changed vertices into each camera), render those, merge with the old frames and diff images to confirm only the expected area changed.
9. **Check the sequence** before encoding: [check_frames.py](../../tools/brickfilm-kit/check_frames.py) for missing, corrupt, black or odd-sized frames.
10. **Sound.** Music, ambience, and one effect per visible event (a click per snapping piece, a whoosh on fast moves, a thud on impacts). Frame f is at t = (f - 1) / 24 s; export the key moments from the build as seconds so you never copy numbers by hand ([frames_to_cues.py](../../tools/brickfilm-kit/frames_to_cues.py)). Mix to 48 kHz stereo, -14 LUFS, peak -2 dBTP ([mix_cues.py](../../tools/brickfilm-kit/mix_cues.py)). Reference levels in [references/post-and-sound.md](references/post-and-sound.md).
11. **Post.** [post_twos.py](../../tools/brickfilm-kit/post_twos.py): frames at 12 fps -> `fps=24`, vignette, fine grain `noise=alls=4:allf=t`, pad to 1920x1080 with bars, fade in 0.4 s and out 0.5 s, H.264 about 13 Mbps with `-tune grain`, AAC 256k.
12. **Final QA and notes.** Watch the whole MP4 and pull frames at key moments with `ffmpeg -ss 4.4 -i video.mp4 -frames:v 1 qa.png`. Write the project README (story, shots, commands, status) and add every new problem you solved to your own errors log.

## Camera language that worked (starting values)

| Shot | Lens | f-stop | Movement |
|---|---|---|---|
| Establishing | 26–35 mm | f/8–11 | push-in 15–20 %, subtle shake |
| Face close-up | 85 mm | f/13 (or computed) | almost static, shake 0.00006 |
| Medium / pointing | 40–45 mm | f/7–9 | rack focus from character to object |
| Assembly / action | 26 mm | f/11 | 30–40 degree orbit |
| Impact macro | 60 mm | f/8 | static, one jolt on the hit |
| Detail (screen) | 70 mm | f/14 | slow push-in |
| Closing gesture | 40 mm | f/11 | gentle push-in or pull-out |

A 17.5 s story that worked: open 2–3 s wide on a lived-in set (slow push-in) -> hook 2–3 s close-up where the expression changes (doubt to idea) -> action 5–8 s (pieces fly and assemble, trails, sparks, one camera jolt on the big hit) -> payoff 3–4 s reaction (the object comes alive, a scare or a laugh) -> close 2–3 s (a wave in a medium shot).

## Review criteria (pass/fail)

Look-dev contact sheet:
- Exposure: nothing burnt, no pink or washed yellow, blacks keep detail. Fix by dividing light watts by ten, not by lowering exposure.
- Framing: figure not cut oddly, headroom in close-ups, face not at the edge, aim the camera at face height (floor + about 33 mm for a standard figure), not the body centre.
- Focus plane on the face or the object that matters; background shows real bokeh.
- No part floats or passes through another; loose pieces rest on a surface (measured, not assumed).
- Hands and arms: no clip through arms; no hand covering the face in a close-up.
- Face: eye spacing like the real head, correct expression on the right frame.
- Set looks lived-in (props, cables, scattered pieces), no black gaps outside the walls.
- Light beams and dust visible but the image is not foggy (volume density 0.2 or less).
- Emissives (neon, LEDs) glow with bloom without clipping to white.

Final sequence:
- every odd frame from first to last exists and decodes; none black;
- contact sheet of the whole film shows continuity of poses, face and light;
- MP4 duration equals audio duration (animation frames / 12 plus any end card);
- loudness -14 LUFS and peak -2 dBTP; clicks line up with landings, the hit with the impact;
- silhouettes read at phone size; feet do not slide during holds; props stay attached through movement.

## Proven vs experimental

- **Proven in production (a 19 s short approved as the quality reference, plus a long series built on the same engine):** real scale; twos with linear cameras; the build order; face decal with EX 66; light wattages above; cycles settings; post chain and bitrate; assemble-by-pieces beat; partial re-render after the eye fix (160 frames, 43 minutes); a fresh agent that only read the project docs built a different short end to end in about 20 minutes.
- **Reference times (one desktop GPU, OptiX):** scene build about 12 s; look-dev of 10 frames about 5 min; final 210 frames at about 16 s each (about an hour); post about 3 min.
- **Experimental / not verified:** driving Blender through an MCP server for production; EEVEE for finals (the shipped work is Cycles); cloud CPU renders beyond tests.
- **Rejected in review:** printed heads when you need expression control; eyes at 120 px; a rig that nods the head more than a few degrees; full-frame fog (density above 0.4).

## Worked example

You want a 15 s brickfilm "the last brick". Shot 1 (frames 1–48, 32 mm, f/11): a figure in a workshop looks at a pile; slow push-in. Shot 2 (49–96, 85 mm): close-up, doubt blinks (2 frames), then the idea face at frame 71 with a small hop. Shot 3 (97–216, 26 mm orbit): 20 pieces fly in and snap together bottom to top, a click on each landing; the last piece lands at 200 with a jolt. Shot 4 (217–300, 40 mm): the figure waves, the new robot waves back. Build with one script, look-dev frames 1, 37, 71, 97, 150, 200, 217, 280 at 960x402, fix, render odd frames at 1920x804, mix with 20 landing clicks, post with bars. The tested starting point in this repository is [The Missing Bridge](../../examples/production/brickfilm/README.md).
