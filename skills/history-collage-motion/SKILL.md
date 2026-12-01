---
name: history-collage-motion
description: "Produce a vertical history-style reel built from cut-out people and objects from archival photos, integrated into a background and animated as a paper collage with measured transitions, narration-driven shot table, captions per word, music ducking and foley. Covers cutout quality gate, light and colour integration, 12 drawings per second animation, transitions with durations, reel structure and shot-length targets, stills before render, deterministic canvas renderer rules, sound sourcing, mix numbers and a delivery check. Use for 20 to 70 second reels about a person, invention or event. For the cut-out step alone use history-collage; for the full edit use history-reel-edit; for audio use history-reel-sound; for final checks use history-motion-qa."
---

# History collage motion

This skill is the map of the history-reel family: it fixes the order of work, the numbers that carry across steps, and where to go deeper. Each step has its own sibling skill; this file keeps the shared rules in one place.

## When to use, when not

Use for a 20 to 70 s vertical reel on a historical person, object or event told with archival photographs that move like cut paper. Do not use for modern footage edits, for stickman acting (`stickman-video`), or for text-only readings.

## Steps and siblings

| Step | Skill | Output |
| --- | --- | --- |
| 1. Script and shot table | `history-reel-edit` | narration, table of shots with duration and source image |
| 2. Cut-outs and integration | `history-collage` | transparent cut-outs, graded to the background |
| 3. Voice, captions, music, foley | `history-reel-sound` | one-take voice, word timings, mix |
| 4. Render and checks | `history-motion-qa` | MP4 plus a pass or fail report |
| Sound transitions | `history-sound-transitions` | sound per transition type |

Details are in [references/cutout-and-integration.md](references/cutout-and-integration.md), [references/renderer.md](references/renderer.md) and [references/sound.md](references/sound.md). The final checklist is in [references/qa-checklist.md](references/qa-checklist.md).

## Procedure

1. **Source and license.** Every image has a recorded source and license. Prefer public-domain archives. Never rely on a single photo for a character: collect a reference with at least two angles.
2. **Script.** 2.3 to 2.7 words per second. Total 20 to 70 s. One idea per shot; the first shot is the hook and shows the most surprising image.
3. **Shot table.** Columns: time, narration words, image, motion, transition. **Median shot 1.33 s, target 1.3 to 1.9 s.** Longer than 2.5 s needs a reason (a reveal or a read).
4. **Cut-outs.** Run the quality gate before animating (see references). A weak mask cannot be rescued by motion.
5. **Integrate.** Match light direction, colour temperature and contrast to the background, add a contact shadow, and add paper edge texture (1 to 2 px lighter edge).
6. **Animate.** Draw on twos: **12 drawings per second** (holding each pose for 2 frames at 24 fps, 2.5 at 30). Small jitter on the cut-out (plus or minus 1 to 2 px, plus or minus 0.5 degrees) in a fixed seeded pattern so a re-render is identical.
7. **Transitions** (measured):
   - tilt cut: hard cut with a 4-frame rotation settle;
   - glitch: 4 frames;
   - fog: soft cross dissolve over 8 to 12 frames, for time jumps only;
   - settle: any scale or position settle at most **2.5 percent**.
8. **Stills first.** Render one still per shot at the middle of the shot and review the whole set as a contact sheet before rendering video.
9. **Render** with the deterministic rules in the references.
10. **Sound** and **QA** as in the sibling skills; deliver only after the checklist passes.

## Montage and rhythm

Cut on the narration word that names the next image, not on a pause. Short shots in the setup, a longer one on the payoff. Never repeat the same motion in two consecutive shots. Keep the camera at most one slow push per 3 shots.

## Sound design (summary)

Voice first, single take. Music bed under the voice with ducking of about 9 dB (attack 30 ms, release 350 ms). Foley on visible actions only (paper slide, stamp, whoosh on a transition). Free sound sources: CC0 collections; record where each sample came from. Measure samples and the mix with a loudness tool; target -14 LUFS integrated for the master.

## Review (pass or fail)

- [ ] Every shot has a recorded image source and license.
- [ ] Cut-out gate passed for each person or object.
- [ ] Median shot length between 1.3 and 1.9 s.
- [ ] No settle over 2.5 percent; no transition not in the list above.
- [ ] Captions follow the voice per word within 40 ms.
- [ ] Loudness -14 LUFS, true peak under -1 dBTP; voice at least 8 dB over the bed.
- [ ] Contact sheet and two close crops reviewed.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Shot-length targets and transition durations | **Proven** in the reels produced with the sibling skills and reviewed by the producer |
| Cut-out quality gate script | **Proven** as a command used before animation; not packaged here |
| Foley approach | **Mixed**: one source set used recorded samples, another forbade code-synthesized foley; this repo recommends recorded samples |
| Retention or growth effect | **Not verified** |

## Worked example (generic)

A 38 s reel about the inventor of a safety device. 9 shots (median 1.4 s). Shot 1: a hand-cut portrait snapping onto a dark background with a 4-frame glitch. Shots 2 to 5 move on twos with tilt cuts. A fog dissolve marks the jump to 30 years later. The final shot holds for 2.2 s on the product. Music is ducked 9 dB under the voice. Stills reviewed, QA clean, mix -14.1 LUFS, peak -1.4 dBTP.
