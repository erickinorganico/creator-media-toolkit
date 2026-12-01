# Figure rig and animated faces

## Rig channels

Classify the imported meshes into `torso, head, hair, armR, armL, handR, handL, hips, legR, legL`, then animate each from a curve dictionary `{channel: [(frame, value), ...]}` (degrees and metres, sorted by frame). The rig keys the root's location and rotation and each part's matrix.

| Channel | Local axis | Typical values |
|---|---|---|
| `yaw` | root Z | turns the whole body |
| `head` | Y | turn +-25 |
| `nod` | X | + looks down, - looks up (-6 = surprise); keep within +-2 on a stiff-neck figure |
| `armR` / `armL` | X | 0 down, -70 forward, -160 to -168 up; +15 for anticipation; keep -55 or less when an arm must not cover the face in a close-up |
| `handR` / `handL` | Z | wrist twist +-30 to 40 |
| `legR` / `legL` | X | step: -18 and +10 |
| `hop` | height (m) | 0.002–0.006 for small hops |
| `back` | m backward | -0.004 when startled |

Place the root once (`position`, `yaw`), store the rest poses, then key every second frame (twos). Sine gestures are added on top: `extra(f)` returns addends.

Proven gestures: scratching the head `armR = -160 + 7*sin((f-f0)*1.6)` with hand 40; pointing `armR = -70` with body yaw toward the object; celebrating both arms -168 and hop 0.004; laughing `nod = 4*sin((f-f0)*1.2)` plus a laughing face; waving `armL = -165` with `handL = 30*sin((f-f0)*0.55)`; scare hop 0.006, back -0.004, legs -18/+10 and a scared face.

Pieces assembled one by one: group parts (`body, armR, armL, head`), reparent each to its group empty, save each piece's FINAL matrix, build the pile pose with resting matrices, then fly pieces from bottom to top (head last), one start every 2.6 frames.

## Animated faces

1. Draw an atlas of expressions: transparent PNG, 4 columns x 2 rows, each cell 512x320 px (draw at 4x and downsample).
2. Make a cylindrical decal slightly larger than the head (x1.004) covering +-68 degrees around the front and the vertical strip of the head, trimmed 6 % at top and bottom. 3.76 px per degree horizontally; vertical and horizontal pixels do not measure the same angle.
3. Key which cell is visible (constant interpolation, on twos) by keying the texture mapping location.

Measurements (compare before changing):

- eyes at +-17.5 degrees = 66 px from the cell centre (the printed reference head); eye height 140 px; mouth at y = 240; eyebrows at y = 92, 10 px further out than the eye;
- open eye 40x58 px (rx 20, ry 29) with a 14 px highlight at top left.

Eight standard cells: neutral, blink, thinking (looking up/left, flat mouth, one brow raised), idea (eyes wide, "o" mouth, brows raised), smile (teeth), laugh (happy arcs, belly laugh), scare (eyes very wide, scream), happy blink. With more than 8 cells use 4 columns x 3 rows and pass the row count to the decal and the keying function.

Acting rhythm: blink 2 frames every 2–3 s and one right before a big change; accompany every expression change with the body; move the highlight or pupil so the character looks at the object they talk about.

Face QA (mandatory): unroll the printed reference head on a top row and your cells below at real proportion; eyes must land where the reference's do; then render a close-up test (85 mm, f/13) and look at it large.
