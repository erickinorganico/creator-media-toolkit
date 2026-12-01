---
name: ik-arm-contact
description: "Make 2D or 2.5D characters whose arms (and feet) reach and touch things without elbow flips, stiff arms, hands in the air or limbs through bodies: named targets computed from the body, a reach window of 0.45 to 0.97 of the limb, a fixed-side elbow rule, arc-blended transitions with a minimum radius, gesture timing limits, draw order, seated characters, and QA thresholds. Includes JS and Python code and a tested Pillow rig. Use for any rigged character with two-bone IK touching a thigh, face, prop or another character. For the rig of a specific mascot use stickman-cover-character; for whole shots use stickman-shot-direction."
---

# Arms, legs and contact with inverse kinematics

For rigged characters, standing or seated, whose hands touch something (thigh, face, moustache, an object, another character). Goal: the elbow does not flip, the hand arrives, nothing goes through anything and the feet touch the floor. Two bones of 58 + 56 px at scale 1; the shoulder is about 70 px above the hip. A working, tested Python version is [`../../tools/stickman-rig`](../../tools/stickman-rig/README.md) (`python -m unittest discover -s tests`, `python -m stickman_rig qa scene.json`). The code of the same idea in JavaScript is in [references/ik-code.md](references/ik-code.md).

## When to use, when not

Use when hands must touch something, a character sits, or QA reports `hand-jump`, `elbow-jump` or `arm-out-of-reach`. Do not use for a 3D character in Blender (`character-3d-animation`, `lego-grip-contact`) or to design the character (`stickman-cover-character`).

## 1. Named targets, not loose coordinates

Every hand goes to a target **computed from the character's own body**, so it follows the pose: `thigh`, `knee`, `belly`, `mustache`, `face`, `high`, `screen`, `armrest`, `side`, `rest`. Use `[x, y]` only for something external (a child's shoulder) and check its reach.

| Target | Where | Distance to shoulder (fraction of arm length) |
| --- | --- | --- |
| `side` (standing) | shoulder plus or minus 20 in x, +108 in y | 0.96: hangs almost straight, away from the body, hand at mid-hip |
| `high` | shoulder +36, -90 | 0.85: bent elbow; never straight up |
| `thigh` (seated) | 62 percent along the thigh, 13 px above | about 0.8 |
| `knee` | knee -2, -15 | about 0.9 |
| `armrest` | shoulder -30 in x, at hip height | the hand rests on the cushion; do not send it to an armrest that is out of reach |

**Reach rule: the target sits between 0.45 and 0.97 of the arm length.** Above 1.0 the arm is stiff and does not reach (QA: `arm-out-of-reach`); below 0.45 the elbow sticks out. The solver caps the wrist at 98.5 percent.

## 2. The elbow: always the same side

"Take the lowest elbow" is unstable: with a vertical arm both solutions tie and the elbow flips from one frame to the next (jumps of 100 px). The rule that cannot flip:

- The elbow always goes to the same side of the shoulder-to-hand line: `n = (-uy, ux)` (perpendicular to the arm direction), elbow = midpoint + `n * h`.
- With the character facing +x this gives only natural bends: a hanging arm has the elbow behind; an arm forward, elbow down; a raised hand, elbow forward and down.
- Legs use the opposite sign: knee forward.
- `elbowF` / `elbowB` = `behind | forward | down` forces a fixed side; use it only if the target does not cross the vertical through the shoulder during the shot.
- Mirrored characters (`dir = -1`) are solved in local space: same rule.

## 3. Transitions between targets

- Always blend: `hands: {F: ['thigh', 'mustache', k]}` with `k = ease(t, t0, t0 + .5)`; nestable `[[a, b, k1], c, k2]` for going and returning.
- The blend goes **in an arc around the shoulder** (interpolate angle and radius, minimum radius 46 px), not in a straight line. The straight knee-to-face line passes next to the shoulder and the elbow whips; the arc sweeps in front of the body like a real arm. Measure the angle with `atan2` without wrapping, so the sweep always passes through the front, never behind.
- Minimum gesture duration: **0.5 s** (0.55 s with an overshoot ease). At 0.35 s the hand moves more than 70 px per frame and reads as a jump.
- The gesture must end at least 0.3 s before a cut.
- Never change the target name from one frame to the next.
- Blend the torso pose with the same `k`, because the target depends on the pose.
- QA limits: hand at most 70 px per frame, elbow at most 55 px per frame (at scale 1).
- A trembling or stroking gesture: a sine on the lean or on the target with amplitude of at most 6 px.

## 4. Draw order and readability

Back leg and arm, front leg, torso, head, front arm. If both hands go to the face: `handsFace: true` draws the back arm after the head.

- The front arm gets a 5 px **outline** (light at 13 percent on dark clothes, dark at 30 percent on light clothes); without it a black arm on a black shirt is a smear.
- Standing: use a standing pose with hip spread of about plus or minus 9 degrees; with a neutral pose the legs overlap and read as one leg, and a bent back arm read as "a raised leg".
- A hand on the face covers eyes or mouth on purpose; if it only grazes the edge of the head it reads as an error. Check in close crop.
- Gaze: `look` within plus or minus 1, or the pupil leaves the eye.

## 5. Seated characters

Armchair facing the camera, character in three quarters:

- The thigh **slopes down** to the cushion edge (knee = hip + (40, 46)); the shin hangs 76 px to the floor. A profile with a horizontal thigh leaves the feet floating in front of the sofa.
- Measure the plate once: cushion back, cushion edge, floor, and the edge of the object that hides the feet. Example: cushion edge y about 776, table edge y about 880 to 890.
- The character's origin follows from its scale: `seatY(s) = 776 + 36 * s`. Adult scale 1.46: hip 706, ankle 887, shoes behind the table edge. Child scale 0.62: feet hang in front of the sofa (correct) and the hip is on the cushion.
- Shadows: one on the backrest and one contact shadow under hip and thighs (alpha 0.42). Without a contact shadow the character looks like a sticker.
- What must be hidden (feet behind a table) is solved with a depth-based front layer, not by cropping the character: see `depth-camera-2-5d`.
- With camera parallax, move characters by the displacement of the cushion point where they sit.

## 6. Walking and feet

Written steps; planted foot within plus or minus 0.38 leg length of the hip; one foot moves at a time; the hip nearly linear; the last two steps land in rest stance (`longform-cover-scene`, `stickman-cover-character`). QA: `foot-slide`, `stride-too-long`.

## Verification

1. Frame QA of every frame: zero `hand-jump`, `elbow-jump`, `elbow-flip` and `arm-out-of-reach` (see `code-animation-qa`; the Pillow rig does it for its own scenes).
2. A close crop of every gesture at three moments: before, middle of the blend, end. Check: the hand touches the target, the elbow bends where an elbow would, nothing passes through the head or torso unless intended, feet touch the floor or are hidden.
3. If a gesture cannot be solved with the targets that exist, add a **named** target (and its reach to the table), not a magic `[x, y]` per shot.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Fixed-side elbow, named targets, arc blend and the QA limits | **Proven**: in a 7-minute video the QA went from 10 flipped elbows to 0 after this rule |
| Seated geometry (sloping thigh, contact shadow, depth front layer) | **Proven** in one video; the producer's review still flagged several seated shots in other videos, so the rule is not applied everywhere |
| The Pillow rig in this repo | **Tested** by its unit tests and demo; not used in a shipped video |

## Worked example (generic)

Seated man, hand to his moustache while talking. Targets: `thigh` at 0.8 of the arm, `mustache` at 0.88. Blend `k = ease(t, 3.2, 3.75, out)` (0.55 s), torso pose blended with the same `k`; the hand sweeps in an arc in front of the chest, the elbow ends below and in front. Add a stroking sine of 4 px at 6 Hz. QA: max hand speed 21 px per frame, max elbow 17, ratio 0.88, no flips. The gesture ends 0.4 s before the next cut.
