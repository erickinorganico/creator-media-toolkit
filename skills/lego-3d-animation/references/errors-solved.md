# Problems already met (symptom, cause, fix)

Keep your own log in this format; the next person should not repeat them.

## Parts, figures and faces

| Symptom | Cause | Fix |
|---|---|---|
| The hand clip passes through the arm | right arm is 3818 at negative x and the right hand needs local x -5; assembled by hand | generate the figure from the validated function |
| Eyes look too far apart | atlas eyes at 120 px (+-32 degrees) | 66 px (+-17.5 degrees, like the printed head); only the 160 frames showing the face needed re-rendering |
| No control over expressions | printed head | plain head + decal atlas |
| The neck passes through the face in a close-up | head nod 8–14 degrees on a stiff-neck figure | limit nod to +-2 degrees; automatic clipping QA ignores pieces of the same character, so check by eye |
| Face close-up shows only hair | camera aimed too high | aim at floor + 0.0325–0.0335 m |
| Macro shot hard to understand | lens too long, camera too close | 60 mm with the camera farther away |
| A plant or prop blocks the shot | set not designed per shot | move it behind or to one side; design the set with each framing in mind |

## Light and look

| Symptom | Cause | Fix |
|---|---|---|
| Pink or washed-out yellow | area lights of 10–50 W at real scale under AgX | 0.1–3 W on areas and nearby spots; only a distant moon-like spot gets tens of watts |
| Everything foggy | world volume 0.4–0.5 | 0.2 shows beams without fog |
| Burnt hair next to a neon | 0.9 W area at 4 cm | 0.1–0.5 W at a few centimetres |

## Blender 5.x

- `action.fcurves` is empty or gone: iterate `layers[].strips[].channelbags[].fcurves`, or set the default interpolation before keying.
- The compositor moved to `scene.compositing_node_group` (a compositor node tree with a group output). `scene.node_tree` no longer works. Glare and lens distortion are configured with node inputs, not attributes.
- A store-installed Blender may refuse to be launched by another program ("access denied"). Use the portable build for terminals and agents.
- Blender's bundled Python has no Pillow: import it only where you draw the atlas, and draw it outside Blender.
- Floating-point noise of about 1e-6 appears between operating systems; compare scenes with a tolerance of 1e-5 (a regression check across 1,520 objects x 16 frames found zero differences after a refactor).

## Environment

- Cloud CPUs cannot render finals (about 200 s per frame in Cycles). For quick checks use 25 % size with 16 samples (about 10 s per frame) or 12 % with 8 samples.
- Windows ffmpeg has no `-pattern_type glob`: use the concat demuxer.
- A job queue that treats any `name.json` as a job will pick up a report file: put reports in a subfolder or use two dots.
- Look-dev with 10–13 frames at half size and 48 samples before the final saves one-hour re-renders.
