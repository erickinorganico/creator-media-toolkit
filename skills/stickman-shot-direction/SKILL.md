---
name: stickman-shot-direction
description: "Write and fix the individual shots of a stick-figure animation: block cycle of 8 to 12 beats, storyboard fields per beat, a shot template anchored to words, acting rules (nobody poses while the narrator speaks, anticipation, reaction holds), IK arms for contact, camera per shot, cold versus warm light, integrated graphics, transitions, sound per action, engine traps and past mistakes, plus the checks to run before calling shots done. Use when a stickman episode has a skeleton and a voice and now needs its shots, or when shots look stiff, repetitive or confusing. For the whole pipeline use stickman-video; for the limb math use ik-arm-contact; for covers and cuts use stickman-deliverables."
---

# Stickman shot direction

The bulk of an episode is its shots: about 100 per 5 to 6 minutes (about 40 per 2 minutes). This skill makes them come out right the first time and fast. The pipeline around them is in `stickman-video`; the API of the direction kit is in [references/kit-api.md](references/kit-api.md); a portable Pillow rig that demonstrates the IK and QA is in [`../../tools/stickman-rig`](../../tools/stickman-rig/README.md).

## When to use, when not

- Use after the skeleton, the voice and the word timings exist, and you are writing or fixing shots.
- Use when review says "stiff arms", "same shot ten times", "bodies float", "reads as low frame rate", "figures overlap".
- Not for covers and cuts (`stickman-deliverables`), not for a single recurring character hook piece (`stickman-cover-short`), not for the script (`what-if-script`).

## Inputs

An approved script and voice; a words file; the skeleton output (`B.bN` beats, `storyboard.md`, the animatic); a direction kit installed beside the engine; `probe` and `snap` tools. See `stickman-video` for how to create them.

## Work cycle (blocks of 8 to 12 beats)

1. **Skeleton once.** Beats of 2 to 5 s with anchors `B.bN`; an animatic with voice already approved.
2. **Storyboard the block.** For each beat write: place and time of day, shot size, the action with a verb, light (cold = what happened, warm = what did not), and the sound of the action. Vary shot sizes and look for visual rhymes with other acts.
3. **Write the shots**: `S(B.bN, (ctx, t) => { ... }, vx)`. Each real shot replaces its animatic card.
4. **Review without rendering**: `probe` and `probe --v` (0 errors); `snap` and `snap --v` on 12 to 30 frames per sheet. Read the sheets, do not assume them.
5. **Fix and continue** with the next block. At the end of an act run a 20 s test render or the animatic to see the pace with the voice.

Delegate mechanical jobs (probe, snap, measuring) to lower-effort helpers; direction is not delegated.

## Shot template

```js
const Wd = window.W;                       // beware: bare W is the canvas width (1920)
S(B.b10, (ctx, t) => {                     // "Your dad makes it on Thursdays."
  const t0 = B.b10, t1 = B.b11;
  camara(ctx, t, t0, t1, { a: [980, 600, 1.0], b: [960, 585, 1.08] });   // the camera lands
  drawRoom(ctx, t);                                                        // background
  const o = { x: 860, y: 900, s: 1.55, dir: 1, t, seed: 7, shirt: '#3a5bd0' };
  const hand = [lerp(1030, 1060, ease(t, t0 + .3, t0 + 1.4)), 742];       // the action has travel
  figure(ctx, { ...o, pose: agarre({ ...POSE.stand, lean: 9, head: 12 }, o, 'F', hand), face: 'sad', look: [3, 6] });
  contacto(ctx, 860, 905, 90);
  ctx.setTransform(1, 0, 0, 1, 0, 0);                                      // from here on: screen space
  tono(ctx, 'frio'); pozo(ctx, 960, 620, 430, .45); sello(ctx, 'THURSDAY - 18:40', t, t0 + .2, t1);
  etiqueta(ctx, 'ENVELOPE', 1060, 600, t, Wd('envelope', t0), { dy: -80 });   // anchor to the exact word
}, 940);                                                                   // vx: vertical framing centre
transicion(B.b30, 'dip', .7);                                              // time or place jumps only
```

## Rules that show most

- **Nobody poses while the narrator speaks.** Every figure does something with a verb. Use the pose library (`explain`, `think`, `shrug`, `offer`, `crossed`, `facepalm`, `headScratch`, `sitLaugh`...). The "elbows out, hands on hips" rest pose repeated in almost every standing shot was a review complaint.
- **Arms.** The kit relaxes only arms that are extended with no contact. To touch something use `agarre()` (bent elbow); if the object is far, `alcance()` moves the body or tilts the torso. Never a generic pointing pose.
- **Acting**: anticipation, action, settle; 0.5 to 1 s of reaction after a heavy sentence; mouth with `habla(t, t0, t1)` for dialogue; a nod on a sad line, not a smiling mouth.
- **Camera**: one framing and one movement per shot; vary wide, medium, close, insert, over-the-shoulder, overhead; at most 1 or 2 sudden zooms per episode.
- **Colour and brand**: cold and a pool of light for what happened; warm for what did not; memories desaturated with 0.3 s fades; one accent per frame; never banners at the top; place-and-time stamps bottom-left (top in vertical); diegetic labels (grey = happened, accent = did not, strike-through on the exact word).
- **Transitions**: a hard cut is the norm. `dip` for time jumps, `whip` for an energetic change of place, `dissolve` only with aligned framings. One per 8 to 10 cuts.
- **Composition**: two figures never cross (cut to a reverse angle); one idea per shot; put `vx` on what matters.
- **Sound**: one effect per visible action and one ambience per place, in the audio script, anchored to the voice (timeline or word file).
- **Real people**: a silhouette with their number and their celebration; no attributed lines, no face, no photograph.

## Engine traps (learned the hard way)

- Bare `W` is the canvas width (`const W = 1920`). The anchor function lives in `window.W`: write `const Wd = window.W;` and anchor with `Wd('phrase')`. The end-of-phrase helper already uses `window.W`.
- `hop()` returns an object `{y, sq, crouch}`. For a jump use `hop(...).y`. Passing the object makes the figure vanish (NaN) with no error in `probe`.
- Repeated phrases ("what if it did?", names, numbers): anchor with `Wd('phrase', B.bN)` or a longer phrase, otherwise the first occurrence wins.
- World edges: with zoom `z` keep the camera centre between `960/z` and `1920 - 960/z`, or a black strip appears.
- Stadium boards (`pitchLevel`): set `window.BOARD = 'YOUR PLACE'` before drawing; the default text is from another story.
- Full-screen graphics in vertical (forks, tables, long numbers) need their own coordinates with `V ? ... : ...`; the vertical window sees about 800 px of the world.
- Replay or POV helpers written for one episode are not copied to new ones.

## Mistakes already made (do not repeat)

- Arms: straight in 30 shots; IK stretched to 100 percent; a hand narrated as gripping with no contact.
- Camera: the same frontal view of the same shop in 10 shots; black strips from leaving the world.
- Transitions: a whip with ghost copies read as "low frame rate"; a dissolve between misaligned globes; a memory entered by hard cut; an iris that revealed nothing because the exterior colour changed at the same time.
- Frozen animation: an arm held up and frozen; a leg held up; a fully static close; graphics and cards with no secondary animation (one episode had 25 still stretches, another 13, all on cards). Give every card a camera drift.
- Flicker: stroboscopic lights (8 one-frame flashes from a neon sign). Use a soft noise flicker.
- Staging: teammates overlapping the protagonist in a celebration; a trophy covering the face.
- Long-video review: a pair of standing figures in the same pose for 48 to 60 s; a figure seated in front of the sofa with feet in the air; a head that peeks alone from behind a counter in ten shots; a vehicle in a different flat style.

## Before calling the shots done

- [ ] `probe` 0 errors in both formats.
- [ ] A short render (about 20 s) or the animatic, then render QA: 0 unintended freezes, 0 one-frame flashes, voice within 40 ms.
- [ ] Contact sheets in both formats read: arms touch what they should, no overlaps, faces not hidden, the vertical `vx` on the action.
- [ ] Every shot has a different size from its neighbours, or a reason.
- [ ] Say what you checked and what you did not.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Skeleton, animatic, block cycle, kit (poses, IK reach, camera per shot, tones, stamps, labels, transitions) | **Proven in production** across an episode of 5:44 (108 beats) and later episodes; probe and snap caught errors before renders |
| Shot-count and time figures (62 shots in about 19 min of agent time) | Measured once, one episode |
| "Cover-style" rebuild of long videos with block-by-block scenes (`longform-cover-scene`) | **Experimental**: pilot approved, the rest delivered as first versions |
| Dynamic-edit variants (more cuts, kinetic inserts, text blocks) | **Experimental**: a first very dynamic cut was toned down by the producer ("less, above all where there are text blocks"); the approved level was 12 to 15 shots per 25 s block, 0 to 2 small onomatopoeia, no tickers or cards, at most 1 or 2 whips and 1 or 2 punch-ins |

## Worked example (generic)

Beat b21 says: "The shop owner counts the cash, again, and it still does not add up." Storyboard row: back office, night; medium over-the-shoulder; owner counts bills, stops, recounts, rubs the back of the neck; cold, one desk lamp; sound: bills riffling, a clock tick. Shot: camera from [940, 590, 1.12] to [950, 580, 1.2] over the beat; `POSE.headScratch` after the second count; `agarre` on the bills; a stamp `NIGHT - 23:50`; a diegetic label `MISSING` on the drawer, strike-through on the word "enough". Cut the vertical window to the hands (`vx = 900`). Then `probe`, `probe --v`, one sheet.
