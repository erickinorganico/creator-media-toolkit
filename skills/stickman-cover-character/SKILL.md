---
name: stickman-cover-character
description: "Draw, rig and animate by code a recurring thumbnail-style character (big black head, large eyes, chest emblem, sticker outline) on a stateless render(t) canvas: proportions, pose controls, two-bone IK for hands and feet, written walk cycle with no foot sliding, outline by dilation, face and acting recipes, prop rules and the errors already seen. Use when a channel wants its cover mascot to move, or when the generic stick figure should be replaced by the cover look. For a 6 to 12 s hook piece with this character use stickman-cover-short (see references/cover-short-piece.md); for 16:9 scenes in a long video use longform-cover-scene; for limb math use ik-arm-contact; for a plain stick figure use stickman-video."
---

# Cover character: rig and acting by code

A mascot designed for a thumbnail, animated on a 2D canvas with `render(t)` and no state. It replaces the plain stick figure when the person asks for "the cover style" or "the new character". A portable, tested Pillow demonstration of the same two-bone IK and QA is in [`../../tools/stickman-rig`](../../tools/stickman-rig/README.md); the numbers below come from a rig that shipped.

## When to use, when not

- Use to draw, rig or animate the recurring cover character, and to keep its design stable across pieces.
- Do not use for a quick generic figure (`stickman-video`), for a long 16:9 scene (`longform-cover-scene`), or for grips and contact maths (`ik-arm-contact`).

## Before writing code

1. Look for an existing kit for the character (index page, animation module, render script, audio script, QA script). If it exists, use it from there; do not rewrite it. If you must recreate it, build it from the spec below and change only the scene and the timeline.
2. Always start from the animation module. Change the scene and the timeline; do not redo the rig.
3. Parameters, not brand: your ink colour (near black), your paper colour, one accent colour for the outline and emblem, a neutral background.

## Fixed design (at scale 1, canvas 1080x1920, floor line `G = 1590`)

| Part | Value |
| --- | --- |
| Head | circle radius 105, centre 98 px above the shoulders, no neck |
| Eyes | two white ovals 30x42 touching each other, pupil radius 14 (about 9.5 when scared), a highlight; the mouth is white, drawn on the black head |
| Torso | stroke 58, hip to shoulders 120 px |
| Arms | 96 + 96 px, stroke 26, round caps; hand is a circle radius 20 (fingers appear when raised) |
| Legs | 92 + 92 px, stroke 30; ankle 28 px above the floor |
| Marks | an original emblem on the chest; white socks with two stripes; sneakers with white sole and toecap. Never a third party's logo or three-stripe mark |
| Outline | white 5 px and, on top, the accent 12 px, around the whole silhouette. It is what lifts the figure off the background |
| Height | about 525 px, 27 percent of the frame height. If you scale, scale everything together |

## How it is built

- `pose(t)` returns everything that changes: hip position `hipX, hipY`, feet `A` (near) and `B` (far), `lean`, `tilt`, hands `hN` (near) and `hF` (far), the face (`f` head turn from -1 to 1 with 0 to camera, `px, py` pupils, `lid`, `wide`, `mouth` in `smile flat o open grin`), `hs` (head pop), `st` (squash and stretch from the feet).
- Every value comes from `key(t, [[t, v, 'back' | 'lin'], ...])`; the default ease is smoothstep, `back` only for something that should bounce (a scare, a text, the camera). No variable accumulates between frames.
- Feet and hands are world targets; elbows and knees come from two-bone IK. Sign convention: the knee goes forward (sign -1), the elbow backward (sign +1); never choose "the lowest elbow" (it flips). The rule for the elbow is in `ik-arm-contact`.
- Draw order: far arm, far leg, torso, emblem, near leg, near arm, head. The near arm goes **under** the head.
- Outline: draw the character on its own canvas with the same camera, tint it to the accent and to white with `source-in`, and stamp it in a circle (24 copies at 12 px, 16 at 5 px) before drawing the character. The outline is computed on screen, so camera zoom changes its thickness consistently.
- Objects the character carries (a bucket) go on the main canvas before the character so the hand ends up on top.
- Internal clock may start ahead of the video (an `OFF` of 0.4 s) so the character is already in frame at the first frame.

## Walking without sliding

- Hip position depends on the cycle `c`: `hipX = X0 + 300 * c`. Each foot spends half the cycle planted (from +75 to -75 px relative to the hip) and half in the air with a lift (about 40 px, plus a foot angle of 0.5 sin(2 pi s)).
- To stop, slow `c(t)`, never the hip. End on an exact half cycle and close with a short step of the rear foot.
- The hip drops about 10 px in double support. The body leans 0.13 rad while walking and returns to 0 on stopping.
- For 16:9 scenes with written steps instead (one foot at a time, 0.38 s per step) see `longform-cover-scene`.

## Acting recipes (proven on one piece)

| Moment | How |
| --- | --- |
| Looking at something | Pupils first (`px, py`), 2 to 3 frames later the head (`f`) |
| Look to camera, "I knew it" | `f` to 0 in 0.15 s, `lid` 0.42, mouth `flat`, hand on the waist, one blink, hold at least 0.4 s |
| Scare | 3-frame anticipation (crouch 16 px), `wide` to 1 with `back`, small pupil, mouth `open`, `lean` -0.27, a 55 px jump, `hs` 1.12, small accent lines |
| Joy | Mouth `grin`, look at the object then at the camera |
| Disappointment | `tilt` +0.1, hip 10 px lower, `lid` 0.45, mouth `flat` |
| Squash and stretch | `st` from -0.08 to +0.12, always from the feet |
| Blink | A 0.07 s pulse in `lid`, one every 2 to 3 s and one just before a punchline |

General rule: no pose change without anticipation; `back` only where it should bounce.

## Errors already seen

- An object hanging at the hip: the legs hide it. Carry it in front of the body (`hipX + 112`).
- A raised arm over the head crosses the face: keep the raised hand far enough from the head to be seen whole.
- Head too close to a prop or a water jet: keep at least 20 px clear counting the outline.
- A target out of reach leaves the arm stiff: check that shoulder to hand is under 192 px (arm 96 + 96) through the whole shot.
- A pop-up text cut off or on top of the title: check the exact frame where it appears, with the zoom applied.
- Painting the outline in world space instead of screen space.

## 16:9 long-video scenes (scale 0.8)

Reach 153 px from the shoulder (254 px above the floor); a planted foot at most plus or minus 56 px from the hip; height 417 px with head radius 84 and head centre 333 px above the floor. Two characters are told apart by silhouette and props (bun, helmet, backpack, apron), not by the torso garment (the near arm hides it). The background may use three colours (for example accent, amber, teal); the character stays in ink and paper. Do not patch an old animation with camera or pose layers on top: write each scene again. Full method in `longform-cover-scene`.

## Review

- [ ] Render, then QA the MP4: no frozen stretches, no wash-outs, every "jump" confirmed intentional (impact, zoom).
- [ ] Contact sheet and a close crop of every new pose, at double size; a 640 px sheet hides a hand or an eyelid.
- [ ] Hand-to-shoulder distance under 2 x 96 px at all times; feet planted within plus or minus 75 px of the hip at scale 1.
- [ ] Never say it "looks good" if you did not see the frame.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Rig, outline method, walk cycle and acting recipes on one 7.5 s vertical piece | **Proven**: the piece was approved as the reference for the style |
| Reuse in 16:9 long-video scenes | **Experimental**: pilot approved at 26 s; the rest of a long video exists as first versions |
| Effects on audience metrics of the character | **Not verified** |

## Worked example (generic)

"What if the faucet never ran dry?" The character walks in with a bucket (hip path 1.7 s, close with a short rear step), sets the bucket under the tap at 1.9 s (carry target to tap target with a 0.3 s blend and an 18 px lift), a drop falls at 2.2 s, he turns to camera at 2.5 s with the look-to-camera recipe, the jet starts at 3.1 s with the scare recipe (2 impact frames, shake that dies in 0.35 s, zoom with overshoot to 1.17), he grins at 4.5 s, the water cuts at 5.3 s, a flat mouth, and a closing label "Lasted 2 seconds." at 6.4 s; cut back to frame 0 at 7.9 s.
