---
name: lego-brickfilm-humor
description: "Write, direct and time physical gags for brick-built minifigure-style animation: five laws of brick humour, a catalogue of reusable gags with recipes and frame counts, what failed in review, timing in frames (anticipation, action, hold, cut), mute and harm tests, sound and original archetypes. Includes a beat-sheet timing checker. Use when a brickfilm or a render needs to be funny without copying anyone's characters."
---

# Brickfilm visual comedy

Make the clips funny because they are built from bricks. References teach a mechanism of the joke only; characters, lines, songs, logos and sets are never copied, and the design is original.

## When to use / when not

- Use when writing or directing a gag, a reaction or a punchline in Blender, or when a finished shot "is not funny" or "is not understood".
- Not for the economics or science of the script (that is a script skill), not for the cut ([lego-dynamic-edit](../lego-dynamic-edit/SKILL.md)), not for camera design ([lego-cinematic-camera](../lego-cinematic-camera/SKILL.md)). Hands and props touching: [lego-grip-contact](../lego-grip-contact/SKILL.md). Things that fly apart: [lego-impact-breakapart](../lego-impact-breakapart/SKILL.md). Base rig and faces: [lego-3d-animation](../lego-3d-animation/SKILL.md).

## Inputs and tools

- A script line or voice word that triggers the gag, the character rig, the scene script.
- [gag_beats.py](../../tools/brickfilm-kit/gag_beats.py): checks a beat sheet (setup, escalation, anticipation, action, hold, cut) against the timing defaults below. [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py) for a mute review.

## The five laws

1. **Everything is a piece.** Water, fire, smoke, explosions, money and ideas are made of bricks: smoke = grey round 1x1 plates; fire = trans-orange flames; water = trans-blue tiles that slide; money = stacks of plain green tiles. The joke is how the brick world solved something ordinary.
2. **Breaking does not hurt.** A hit separates the figure into head, hair, torso, arms, legs; the parts bounce and re-assemble or the figure reappears intact. No blood, no injury: dark humour is resolved with loose parts and an impact out of frame.
3. **Limited joints are the joke.** No knees, the whole body turns to look, hugs with clips, jumps "in one block". Exaggerate the limits instead of hiding them: duck walk, whole-body turn, stiff arms when celebrating.
4. **Toy logic.** Characters build absurd solutions from what is at hand in seconds; studs work as prizes and coins; scale is a child's: a cup can be a building and a pencil a pole.
5. **Pantomime first.** The earliest games told everything without dialogue: big gestures, readable silhouettes. Every gag must be understood on mute, because lips and voice come later.

## What failed in review

- **"Split in two"** (torso and legs facing different ways for a long time): unreadable. Not used as a held state. Act indecision with the whole figure: turn one way, then the other, a step toward each option, tug-of-war.
- **Gags that only work with on-screen text** (car or shirt models, top views of objects): empty without labels. They need a character who reacts.
- **Extras without a function:** a loose head, a floating mask, a random figure facing camera. Each figure in frame needs a readable action.
- **Long slow gags.** A gag held 4 s is boring: short setup, fast action, hold 12-24 frames, then cut.
- A mask or prop in a hand must be parented to it or disappear; floating props read as an error.

## Gag catalogue (recipes at 24 fps, on twos)

| Gag | What happens | How |
|---|---|---|
| Break and rebuild | Hit, figure bursts into parts, rebound, re-assembles in reverse or reappears with a pop | Unparent the parts and key short ballistic paths (8-12 frames) with spin; the rebuild is the same curve reversed with an ease-out. |
| Black-humour cliff | A character is pushed off a cliff, impact out of frame, returns intact with a pop | Works in two beats: the push on a line like "something that does not come back", the payoff much later. |
| Fourth wall | Chair turns, looks at camera | yaw 0 to camera in 10-14 frames, hold 12-24 with the expression changing (surprise to forced smile). |
| Lightning build | A swirl of pieces assembles into an absurd solution (2-3 s) | Each piece starts on a random spiral position and lands with a 1-frame rebound; the last click is dry with 4 frames of hold. |
| Optimism in disaster | Smiles and waves while everything collapses behind | Fixed smile, chaotic background, rack focus from character to background. |
| Anticlimax | Epic set-up (crane, pause), tiny result | Slow crane plus hold, then cut to a top view of the tiny object. |
| Rule of three | Two normal tries, third absurd | Three equal-length blocks; the third breaks with a break-apart or an unexpected jump. |
| Background gag | An extra does something absurd out of focus | Looping action (pushes a box that does not move, chases a piece), kept out of focus. |
| Block jump | Celebration with rigid hops, arms up | `hop` in saw-tooth (3 frames up, 3 down), arms at -150 degrees. |
| Duck walk | Comic hurry without knees | Step cycle amplitude 22 degrees, six cycles, plus +-6 degree yaw sway per step. |
| Tug of war | Wants two things: advances toward one, pulled back | Whole figure shifts +-8 mm and the head turns. Replaces "split in two". |
| Wrong piece | Assembled with a part that does not fit and does not notice | Swap hair or the colour of one part; the face stays serious. |
| Collect studs | Breaking something frees studs that the character "sucks in" | Coloured 1x1 cylinders flying to the hand with ease; no numbers. |
| Money rain | Stacks fall | A short library clip. |

## Timing (24 fps, acting on twos)

- **Anticipation 6-8 frames; action 2-4 frames; reaction hold 12-24 frames.** The laugh lives in the hold. Impacts may be keyed on ones so that they hit.
- **Cut 4-6 frames after the climax,** not before. A gag that needs explaining does not work.
- If the cut will be sped up by 1.15, holds shrink: give them 2-4 more frames.
- Camera: a whip pan to reveal the disaster, a slow push to the face at the look-to-camera, a fixed quiet wide shot for slapstick (it reads better without motion).
- In the edit the gag is a shot of 1.2-3.4 s that illustrates a specific word of the voice; write that word into the EDL.

Check a beat sheet:

```
python tools/brickfilm-kit/gag_beats.py skills/lego-brickfilm-humor/references/example-gag.json
```
It prints each beat in frames and seconds and exits 1 on a violation (an even start frame on twos, a hold of 40 frames, a gap between beats, a missing cut value).

## Sound

Toy-mouth effects ("fiu", "pum", "vrrr") fit child-play logic; brick clicks when assembling; a rain of plastic pieces on a table for a break-apart; a falling whistle for the cliff; a cash-register ping for money. Procedural versions work (numpy, no licences). Epic music that cuts dead for the anticlimax. No songs or lines from commercial films or games.

## Original archetypes

- **The serious enthusiast:** takes the topic very seriously, so things happen to him; makes mistakes with total confidence and holds the smile in disaster; can also anchor a news desk. Keep the same outfit in every shot (no T-shirt over the suit, not even in the arena).
- **The incompetent egotist:** thinks he is the hero, boasts and fails.
- **The literal one:** obeys exactly ("he said throw it" and he throws it).
- **Extras with lives:** every background figure has a micro-story.

## Limits

No known characters, pets or sets from films or games, even recoloured; no known lines, titles, logos or branded boxes. No baked-in numbers, flags or text: text is composed later, and only when requested. Dark humour: impact out of frame, break-apart instead of harm, the character returns intact. Satire criticises ideas, not real people.

## Procedure to write a gag

1. One-line premise and the voice word that triggers it.
2. Brick translation: which law makes it visual? Look in the inventory for a rendered gag before inventing a new one.
3. Beat sheet in frames: setup 24-36, escalation 36-48, payoff action 2-4 plus hold 12-24, optional extra payoff (look to camera or background gag). Run `gag_beats.py`.
4. **Mute test:** is it understood without sound?
5. **Harm test:** could anyone read it as real violence? If yes, make it a break-apart out of frame.
6. **Continuity test:** outfit, no loose extras, no floating pieces.
7. Build with the existing helpers, look-dev one frame per beat in a mosaic, then render.
8. Log each beat's frame range in the shot manifest so the edit can retime it.

## Review criteria

Silhouette readable at thumbnail size; consequence punctuated by a distinct pose or sound; holds present; no part of the gag only works with text; the cut comes 4-6 frames after the payoff.

## Proven vs experimental

- **Proven:** the five laws, the failure list and the timing defaults (from two feedback rounds on a production). The catalogue entries were rendered at least once.
- **Experimental:** `gag_beats.py` encodes the defaults; it was tested on a hand-written beat sheet of the example scene (the plate seats and the courier reacts), not on every catalogue entry. A good gag can break any default; the tool only makes the break deliberate.

## Worked example

In [the example scene](../../examples/production/brickfilm/scene.py): the courier hears something (setup, frames 201-225, the head turns), the plate glides in (escalation, 225-305), it hovers and starts to drop (anticipation 305-313), it seats and bounces with a click (action 313-317), and the shot holds 24 frames (317-341) before the courier crouches to cross. The last hop on the far platform is a separate small gag. [references/example-gag.json](references/example-gag.json) is that beat sheet and passes `gag_beats.py`.
