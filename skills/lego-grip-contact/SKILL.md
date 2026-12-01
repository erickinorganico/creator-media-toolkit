---
name: lego-grip-contact
description: "Make a minifigure-style hand really hold, take, hand over and release a prop in Blender, and prove that nothing passes through anything: the geometry of the C-shaped hand (hole, axis, opening), bar and edge grips, hanging bags, direction rules so the prop reads on camera, and an automatic triangle-overlap QA. Includes a no-constraint grip module and an intersection checker, both tested. Use for any hand-prop contact or a clipping review."
---

# Grip and contact for brick figures

A prop that is "stuck to the arm" is rejected on sight: it melts into the sleeve and does not turn with the hand. A brick figure holds things inside the C of its hand piece. If the prop is not in that C, it is not held.

## When to use / when not

- Use whenever a hand takes, carries, hands over or drops something, and before queueing any scene where figures, props and sets are close together.
- Not for pieces flying apart after a hit: [lego-impact-breakapart](../lego-impact-breakapart/SKILL.md). Not for 2D arms (that is inverse kinematics in a different skill). Rig and faces: [lego-3d-animation](../lego-3d-animation/SKILL.md). Gag timing: [lego-brickfilm-humor](../lego-brickfilm-humor/SKILL.md).

## Inputs and tools

- A rigged figure with hand objects (any object whose origin is the held point), a prop mesh, a scene script that poses every frame.
- [grip_follow.py](../../tools/brickfilm-kit/grip_follow.py): `Grip` makes a prop follow a hand with explicit keys (no constraints, so it is identical on a render farm), eases the grab from the prop's current pose, optionally hangs the prop on a damped spring, and releases it onto a surface. `export_registry()` writes the intentional contacts.
- [intersection_qa.py](../../tools/brickfilm-kit/intersection_qa.py): triangle-BVH overlap test between groups of objects, every N frames, with `--ignore` and `--grips` to skip contacts you made on purpose.
- [references/grip_selftest.py](references/grip_selftest.py): runs the grip module in Blender and asserts the behaviour.

## Hand geometry (a C-shaped hand piece, LDraw part 3820; measured with a BVH, metres, the piece's own space)

| Fact | Value |
|---|---|
| Hole centre | (0, 0, -0.0032) |
| Hole axis (the bar passes through) | local +Y |
| Free radius | about 1.44 mm in x, about 1.0 mm in z; a standard bar is 3.18 mm across |
| Opening of the C | toward local -Z |
| Hand turn (`handR` / `handL`) | about local Z, the axis of the opening |

At rest (hand angle 0) the hole axis is vertical and the opening faces forward: it holds a vertical pole. At +-90 degrees the axis is horizontal (left-right).

## Two modes

- **bar:** a handle, cord, stick or the body of a sweet passes through the hole. Give `local_pos` (centre of the gripped part) and the direction of the part; the rest of the prop hangs out of the opening.
- **edge:** a flat object (banknote, coin, newspaper) goes into the slot: its edge is in the hole and the body leaves through the opening, about 1 mm of the edge inside.
- **hang=True:** the prop turns freely about the hole axis and seeks the vertical with a damped spring (stiffness 90, damping 7 by default): a bag on its handle swings and settles. Without it the bag stays rigid.
- **Release:** the prop keeps its last pose at `release_frame` and falls to `surface_z` over `fall_frames` with gravity-like acceleration, flat if `flat=True`. The person who picks it up takes it with a new `Grip` whose `settle_frames` (about 4) eases the prop into the new hand with no jump.

```python
from grip_follow import Grip, export_registry
g = Grip(prop, hand_R, grab_frame=11, settle_frames=4, local_pos=(0, 0, -0.0032),
         release_frame=41, surface_z=0.0)
for f in range(1, LAST + 1, 2):
    pose_figure(f)        # arms, hands, body
    g.update(f)           # AFTER the hand is posed
export_registry("grips.json")
```

## Direction rules so the grip READS

- A flat object in the slot always contains the direction of the forearm. With the arm low and a frontal camera you see it edge-on. To show it to a frontal camera: arm at -100 to -110 degrees, hand +-90, cosine to camera 0.9 or more (measure it: normal of the flat face dotted with the direction to the camera).
- A bag needs a handle, the hand at +-90 and `hang=True`. With the hand at 0 the handle is vertical and the bag does not hang.
- **Bag with the arm raised (-130 to -150): no.** Hair and head are crossed by every swing (measured over the whole +-90 sweep). Use the arm forward (-110), hand -45 and keep the prop away from the body.
- High arm with an object beside the face: it must not cover the face. Try -100 to -105 before -118.
- Gripped length must exceed the hand (about 4.9 mm along the axis); thickness between 0.7 and 3.2 mm.
- Piles on a figure (money rain, debris): remove clashes at key frames; the core of the pile gives it volume.
- Loose arms over a counter: lift the arm if what it carries would sink into the top.
- Sellers behind a counter: 15 mm from the back edge (at 4.6 mm arms and hands crossed it).
- An object between two hands (a box): its width equals the measured inner distance of the hands.
- **Head:** a brick head turns about the vertical axis only; limit nod to +-2 degrees. At 8-14 degrees the neck of the torso crossed the face in close-ups. The overlap QA ignores pieces of the same figure, so it will NOT catch this: look at close-ups.
- **A loose sleeved arm** is read as "two arms joined" unless the shoulder is out of frame (top views). If the shoulder shows, use the whole figure and put the hand at the SIDE of the object (bounding box + 5 mm), not its centre.
- Rows of figures in front of a counter: start 16 mm in front of the counter and move back, never on top of it (one scene produced 2,452 overlapping triangles).

## Procedure

1. Pick the mode and the pose; place the grip target on the prop (the held part, not its centre of mass).
2. Pose every key frame; call `update(f)` after posing. Register the grips (the registry keeps the intentional contacts).
3. Run the overlap QA before queueing (mandatory):

```
python intersection_qa.py --blend scene.blend --every 4 --grips grips.json --ignore-group Table --report qa.json
```
   It tests different groups against each other (groups = topmost parent, or `--group-by name`), prints the pairs with frame and maximum overlapping triangle pairs and exits 1 above `--fail-at` (default 20).
4. Read it: 1-3 pairs are grazes, look at them; dozens are real pass-throughs, fix before rendering. A boot resting exactly on a surface can report coplanar overlaps; leave a 0.1-0.2 mm gap.
5. Look at near and far camera views of approach, lift and release (a still of three frames each).

## Review criteria

- The prop turns with the hand and never floats; the release has no jump; the pickup eases in.
- No overlap pairs above the grazes; no hand covering the face in the close-up; no object blocking the shot.
- A deliberate contact is registered, not silenced by a global ignore.
- Look-dev the same frame before and after any lighting change that comes with the grip.

## Proven vs experimental

- **Proven (production, a 3820-hand pipeline):** the hole geometry, the two modes, the direction rules, the BVH QA every 4 frames.
- **Tested here:** `grip_follow.py` with the self-test above (follow, no jump at release, rest on a surface, hang settles within 3 degrees of vertical); `intersection_qa.py` on the example scene, where it found boots coplanar with stud tops, a toe digging into the plate edge and a crouch that pushed the feet into the studs, all fixed in the example. Not tested: real hand pieces imported from LDraw, two-handed grips.
- The spring constants are starting values; a heavier bag wants lower stiffness.

## Worked example

```
python tools/brickfilm-kit/intersection_qa.py --blend scene.blend --every 2 --ignore-group Table --ignore-group Bokeh
groups: {'Platform': 26, 'Bridge': 13, 'Courier': 17}
no overlaps found between different groups
```
On the first version of the [example scene](../../examples/production/brickfilm/scene.py) the same command reported `Courier:Platform ... max triangle pairs=95` (the lean-in lowered the feet into the studs) and `Bridge:Courier ... 66` (the toe entered the plate before the step-up began). The fixes: a lean now lifts the root by `0.15*sin(lean)`, the step-up on to the plate starts 0.4 scene units earlier, and resting poses keep a hair of clearance. After that the QA returns no overlaps every 2 frames.
