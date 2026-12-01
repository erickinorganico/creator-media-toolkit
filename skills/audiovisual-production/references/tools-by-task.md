# Tools by task

Read only the skills you need from your active profile. These are capability names, not dependencies that install or authenticate themselves.

| Job | Entry |
| --- | --- |
| Project contract, structure and timeline in HyperFrames | the `hyperframes` skills in [`vendor/hyperframes`](../../../vendor/hyperframes/) |
| A readable timeline in Studio | HyperFrames Studio skill |
| Direction and general composition | HyperFrames creative skill; the brief has priority over a house style |
| Animation, masks and camera | HyperFrames animation and keyframes skills |
| Look for an existing component or overlay | the HyperFrames registry, before programming it from scratch |
| Audio already placed, automation and ducking | the HyperFrames audio skill, or [audio-workflow](../../audio-workflow/SKILL.md) |
| Validate, preview, render and diagnose | the HyperFrames CLI skill |
| Native scene with layers, camera and typography | [`vendor/tesseract`](../../../vendor/tesseract/) motion skill |
| Montage, color, sound and project | the Tesseract video skill and its color reference |
| Building an editor interface | Tesseract editor skill; it is not the route to animate photos directly |
| Sound design and effects bank | `sound-effects` in [`vendor/barty-motion-graphics`](../../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md), only the categories you need |
| Measuring and analyzing sound | [earshot](../../../vendor/earshot/skills/earshot/SKILL.md) by MCP or documented local CLI |
| Cutting existing footage | [professional-video-editing](../../professional-video-editing/SKILL.md) and [`vendor/ffmpeg-skill`](../../../vendor/ffmpeg-skill/SKILL.md) |

HyperFrames keeps the editable HTML and GSAP project; Tesseract can export scenes to integrate into that edit without replacing it. FFmpeg is for finishing, mixing, trims and verified patches. Do not attribute an animation to Tesseract if no real project or export exists.

A kit default (sound bank, palette, grain, resolution, typeface) does not replace human decisions. Do not load every skill or activate models and services merely because they exist. If a capability is not in the client but is in another environment, keep that split or report the gap; do not assume shared connections.
