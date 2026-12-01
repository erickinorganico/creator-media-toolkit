# Rig, arms, acting

Companion to `ik-arm-contact` (limbs and contact) and `stickman-cover-character` (a recurring rigged character). A portable Pillow demonstration of everything below lives in [`../../../tools/stickman-rig`](../../../tools/stickman-rig/README.md).

## Figure basics (engine figure at scale 1)

- Black or ink silhouette with a thin warm rim light, curved tubular limbs, eyes with a gaze direction, 15 expressions.
- Arm: two bones of about 58 + 54 to 56 px; shoulder roughly 70 px above the hip. A target at 0.45 to 0.97 of the arm length is natural; more than 1.0 gives a stiff arm that does not reach; the solver caps the wrist at 98.5 percent.
- Rest posture: far hand hangs near the hip, never "elbows out" by default. Standing figures use a hip spread of about 9 degrees; with both legs stacked the pose reads as one leg.
- Sitting: the thigh slopes down to the cushion edge (knee = hip + about (40, 46)), the shin hangs about 76 px to the floor. Measure the plate once (cushion back, cushion edge, floor, the edge of the object that hides the feet). A seated figure drawn with a horizontal thigh floats in front of the sofa.
- People who really exist: a stick figure with their number and their celebration; no face, no photograph, no quoted sentence.

## Anything that touches something

Target names computed from the body (`side`, `rest`, `chest`, `waist`, `thigh`, `knee`, `belly`, `face`, `up`, `armrest`), never loose coordinates except for something external. The elbow is on a fixed side of the shoulder-to-hand line (`n = (-uy, ux)`), the hand blends between targets in an arc around the shoulder (minimum radius 46 px), a gesture takes 0.5 s or more (0.55 s with an overshoot ease), and it ends at least 0.3 s before a cut. QA limits at scale 1: hand 70 px per frame, elbow 55 px per frame. Full rules in `ik-arm-contact`.

`grip(pose, o, 'F', [x, y])` sets the arm by two-bone IK with a bent elbow; `reach(o, 'F', target)` moves the body or tilts the torso (up to about 20 degrees) until the hand arrives at about 80 percent of full extension. A generic pointing pose is only for really pointing.

## Pose library (21 gestures that replaced "standing")

`explain`, `think`, `shrug`, `offer`, `crossed`, `facepalm`, `wave`, `index`, `open`, `carry`, `slump`, `crouch`, `sitBack`, `sitLaugh`, `sitReach`, `cheerBent`, `cheerSit`, `headScratch`, `pockets`, `shy`, `neck`. Rule: any arm extended forward with no contact is relaxed automatically into a gesture with a bent elbow and a slow sway (a pose that carries explicit IK is exempt).

## Acting

- **Anticipation, action, settle** in every movement: dip slightly before lifting; bounce and settle after a hit. Overshoot ease only on things that should bounce (a scare, a text, the camera).
- **Reaction after a heavy sentence**: 0.5 to 1 s with a face (sad, tender, shock) before cutting.
- **Dialogue inside narration**: move the mouth with a speaking signal derived from the word timings only for that line. On a sad line use a nod, not a smiling mouth.
- **Eyes lead**: pupils move first; the head follows 2 to 5 frames later. A look to camera ("I knew it"): head to 0 in 0.15 s, lids at 0.4, hold 0.4 to 0.6 s or more. Blinks come from an explicit list, one every 2 to 3 s and one just before a punchline; never in the middle of a push to the face.
- **Walk**: one foot moves at a time, `lift = sin(pi u) * 30 px`, steps of about 0.38 s, the hip nearly linear, a 10 px hip dip on weight shift, 0.10 rad lean while walking, the planted foot never slides, the last two steps land in the rest stance. Slow down by slowing the cycle, not the hip.
- **Nothing frozen**: a held arm or leg, a static close and cards without secondary motion were flagged in QA. Give every card a slow camera drift and every hold longer than 1.5 s a secondary action (typing, a blink of a screen, a breathing sway).
- **Two figures in one shot**: hips at least 200 px apart so heads do not overlap; the one who acts stands on the side that leaves the action free; a figure who teaches points at the screen, never at another figure's head.

## Staging mistakes that really happened

- Arms straight ahead in 30 shots; IK fully stretched to 100 percent.
- A grip narrated without any contact in the picture; an effort shorter than its sentence; standing up played as a rigid rotation.
- Teammates overlapping the protagonist in a celebration; a trophy covering the face.
- The same frontal view of the same room in ten consecutive shots (a long video was rebuilt because of this).
- Chin and body cut by the frame edge; a head peeking alone above a counter for the same framing about ten times; a seated figure squatting in front of the sofa; a bicycle drawn through the legs; two heads stacked in a close-up so you cannot tell who reacts.
- A vehicle drawn in a flat style different from the rest.

## Long-video shot review (three questions per shot)

(A) Is the action readable? (B) Does the body occupy a believable place in the set (feet on the floor or hidden by something in front; not standing on furniture)? (C) Does it repeat a shot that already told the same thing? Review contact sheets at one frame every 3 s, per video, and write a table of time, criterion and what changes. Say plainly that a sheet review does not cover pace or mix.
