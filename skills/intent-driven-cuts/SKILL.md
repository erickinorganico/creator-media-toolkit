---
name: intent-driven-cuts
description: "Choose, time and review each cut or transition by what the viewer must understand or feel at that change of shot. Covers match cuts, cut on action, J-cuts and L-cuts, smash cuts, inserts, cutaways, cross-cuts, reaction and eyeline cuts, jump cuts on talking heads, montage, whip pans and cut-to-the-beat, with dosage limits, per-word timing, ffmpeg recipes and a cut-by-cut review. Use when planning or reviewing the montage of any video: filmed, screen-recorded, animated or narrated. For the full recorded-footage workflow pick professional-video-editing; for a literal graphic match built in code pick literal-match-cut."
---

# Edit cuts by intent

A cut is chosen for what the viewer has to understand or feel at that change, not because it looks good. This skill is the repertoire, the rule for choosing, the dosage, and the review.

Use it with [professional-video-editing](../professional-video-editing/SKILL.md) (recorded footage), [fast-paced-retention-editing](../fast-paced-retention-editing/SKILL.md) (high energy), [literal-match-cut](../literal-match-cut/SKILL.md) (a match cut built in code from aligned public-domain images) and [audio-workflow](../audio-workflow/SKILL.md) (the sound side of J/L cuts and sound matches).

## Evidence tags

**Creator rule**: a rule one creator fixed for their own pieces and applied on real work, not independently measured. **Upstream**: measured or documented by a pinned third-party tool. **Not verified**: no source shows it shipped.

## Inputs and tools

- A shot sheet or edit decision list (one row per change of shot): [`templates/shot-list.csv`](../../templates/shot-list.csv) and [`templates/edit-decision-log.csv`](../../templates/edit-decision-log.csv). Add a `cut` column, an `intent` column and the voice word the cut lands on.
- Per-word voice timings (see [auditable-local-transcription](../auditable-local-transcription/SKILL.md)). Use the words, not the eye.
- Tools: [`join.py`](../../vendor/ffmpeg-skill/scripts/join.py) (`--transition none`, `--audio-lead`, `--audio-lag`), [`broll.py`](../../vendor/ffmpeg-skill/scripts/broll.py) (cutaways), [`cut.py --snap beats`](../../vendor/ffmpeg-skill/scripts/cut.py), [`scenes.py --beats`](../../vendor/ffmpeg-skill/scripts/scenes.py), [`tools/edit-review/edit_review.py strip`](../../tools/edit-review/edit_review.py) for cut strips. Plain ffmpeg recipes for each cut are in [cut recipes](references/cut-recipes.md).

## Procedure

1. For each change of shot in the script or rough cut, write one line: **what must happen in the viewer's head** (compare, be surprised, anticipate, understand a detail, feel time pass, keep listening). If you cannot write it, the cut is probably unnecessary: build a straight-cut baseline first.
2. Find that intention in the table below and take the cut that serves it.
3. Record the cut in the shot sheet next to the time and the voice word it lands on.
4. Check the rules and dosage below.
5. Review each striking cut with a frame strip and, for joins, by ear (below).

## Choose by intent

| I want the viewer to... | Cut | How to do it |
| --- | --- | --- |
| See that two things are the same idea | **Graphic match cut** | Same shape at the same point and size across the cut; align size, position and orientation of the main shape |
| Feel continuity between eras or places | **Movement match cut** | The gesture or direction of movement continues in the next shot; match speed and direction |
| Discover a parallel without being told | **Conceptual match cut** | Two different images joined by the idea (ruins and empty offices); the voice should be silent or say one word |
| Laugh or be startled | **Smash cut** | Hard cut to the opposite with no transition and an abrupt change in sound texture |
| Understand a detail | **Insert** | Close-up of the object being named, 0.6 to 1.5 s, held until the detail is legible |
| Breathe or see context | **Cutaway** | A related resource shot (the clock while someone waits) |
| Compare two things happening at once | **Cross-cut** | Alternate A-B-A-B, shortening each time, or use split screen; give both lines a spatial or temporal cue |
| Feel the reaction | **Reaction cut** | Face or gesture immediately after the event |
| Look at what the person looks at | **Eyeline match** | The look, then its object, preserving the direction of the gaze |
| Feel that a lot of time has passed | **Montage** | Series of 0.3 to 1 s shots with the same composition and distinct progress states; keep causal order |
| Not notice the cut | **Cut on action / invisible cut** | Cut mid-movement, or cover the frame with an object, black or a wipe; match direction and speed through the cut |
| Feel speed | **Whip pan** | Sweep with motion blur in the same direction in both shots |
| Notice that time jumps | **Jump cut** | Same framing, remove a stretch; natural on a talking head, alternate the framing (see below) |
| Anticipate what comes next | **J-cut** | The next scene's audio enters 0.3 to 1 s before its picture |
| Keep listening while seeing something else | **L-cut** | The voice or sound of the previous scene continues over the new picture (proof, context or reaction) |
| Join two scenes by ear | **Sound match** | One sound becomes a similar one (typewriter to keyboard) |
| Feel rhythm | **Cut to the beat** | The cut lands on the music hit or the strong syllable |

Transitions are not cuts; use them sparingly: dissolve (memory, time passing), fade to or from black (open or close a block), wipe, a zoom that connects two places, flash, freeze frame (underline or explain).

## Where each cut pays off (match it to your format)

| Cut | Best for |
| --- | --- |
| Graphic and conceptual match cut | metaphors, history ("it does not repeat, but it rhymes"), reflective pieces with paintings |
| Smash cut, reaction cut | humor and irony |
| J-cut, L-cut | documentary narration, interviews, tutorials: the thing that makes homemade sound professional |
| Insert, cutaway | explanations and tutorials |
| Cross-cut | historical or product comparisons |
| Cut to the beat, montage | reels and shorts |

## Rules

- **The cut obeys the text.** What is seen at the cut is what is said at that instant. If the voice says "clock", clocks are seen, not round plates.
- **The cut lands on a word**, almost always the key word or the start of the phrase. Use the per-word timestamps. Transcripts often end a word 40 to 80 ms before the sound has decayed: cut after the word fully decays. **Upstream.**
- **One striking cut per idea.** Two match cuts in a row cancel each other.
- **Sound cuts before or after the picture** (J or L) in at least a third of the changes. Picture and sound cutting at the same moment all the way through feels like a slideshow. **Creator rule.**
- **Never cut inside a phrase.** Remove dead air between phrases, keep natural beats (after a comma, after "first,"), and drop a filler only when silence is on both sides.
- **A shot needs a job.** Every shot records what the viewer expects and what new information or consequence it supplies. Review adjacent shots as silhouettes with the headings hidden: if they look like the same card reveal with different words, redesign the weaker one.
- **Do not copy a cut's feel from a reference blindly**: borrow the mechanism, not the branded content.

## Dosage

| Device | Limit | Tag |
| --- | --- | --- |
| Match cuts | 1 to 2 per minute at most | Creator rule |
| Smash cut | 1 per short piece | Creator rule |
| Punched-in zoom | Avoid repeating it. One creator rejected a repeated "punched zoom". When it is used, once per real punchline (about every 2 to 3 minutes in a long piece): 115% for that line only, then back | Creator rule / Upstream |
| Jump cuts inside one scene | Alternate framing 100% and 107.5% so it reads as a camera change; a new scene always opens at 100%; B-roll is always 100% | Upstream |
| Flashes and film burns | Only at block changes | Creator rule |
| Effect-heavy cuts | Far enough apart that each registers; do not add a whoosh to every cut | Creator rule |
| Shot length in a high-energy short | Average 1.1 to 1.4 s, none over about 2.8 s; first cut at 0.6 to 1.0 s on the first charged word. The 1 to 2 s figure is a pacing diagnostic, not a metronome: keep longer holds when a performance or a developing action earns them, and write the reason | Upstream |

## Recorded-footage specifics

- **Talking head**: cut between phrases; use B-roll or an insert over a join instead of an effect; a jump cut that cannot be hidden gets the 100/107.5% alternation.
- **Interview or multicam**: cut to the reaction a beat after the line lands; switch cameras on the start of a phrase, not mid-word; avoid cutting between two similar angles (a tiny jump reads as a mistake).
- **Screen recording**: cut on the click or the keystroke; an insert of the control being named, 0.6 to 1.5 s; keep the cursor visible.
- **Continuity** across an action cut: eyelines, screen direction (do not cross the 180 degree line without a cutaway), prop positions, and room tone under the join.
- **J and L with real clips**: you need handles. A J-cut of 0.5 s needs 0.5 s of audio before the picture's in-point; with `join.py --transition none --audio-lead 0.5` each boundary costs 0.5 s of a clip.

## Review before delivering

- [ ] Every cut has an intent written in the shot sheet.
- [ ] A strip of 10 to 12 consecutive frames (5 to 6 each side) for every striking cut has been looked at: `python3 tools/edit-review/edit_review.py strip final.mp4 --cuts 12.4,31.0 --before 6 --after 6`. The cut frame is not white, not black, not a duplicate; whip pans have no stepped ghost copies.
- [ ] What is seen at the cut matches the word that sounds.
- [ ] At least a third of the changes use a J or L (or are deliberately sound-led).
- [ ] The passage was watched at speed, not only stepped through; the voice edit was listened to for clipped words or missing room tone.
- [ ] Striking cuts are spread out and within the dosage.
- [ ] For a code-animated piece, no flash or transition frame washes the image out (mean luma above about 205 of 255) and there are no unexpected black frames; see [code-animation-qa](../code-animation-qa/SKILL.md) for the measure-then-look procedure and thresholds.

## Proven vs experimental

| Item | Status |
| --- | --- |
| The table of intents, the rules and the dosage limits | Creator rules used on real pieces; no independent measurement |
| Cut-to-the-beat and montage for reels | Not verified as to effect; shot-length numbers are from a third-party study of top reels (Upstream) |
| 100/107.5 framing alternation and 115% punch-in | Upstream (real edit feedback) |
| `join.py --audio-lead` / `--audio-lag`, `broll.py` | Upstream tools; not re-tested in this project's pieces |
| The ffmpeg recipes in the reference file | Run once on synthetic clips for this skill; check on your footage |

## Worked example

A tutorial about changing a camera setting, 90 seconds, narration over screen recording.

| Time | Voice | Intent | Cut | Note |
| --- | --- | --- | --- | --- |
| 0.0 | "This setting ruins half your photos." | Stop the scroll, show the result first | Smash cut from the bad photo to the fixed one at "ruins" | Hard cut, one per piece |
| 6.2 | "Open the menu." | See where | Cut on action on the click | Cursor visible |
| 9.8 | "...the shutter speed..." | Understand a detail | Insert 1.1 s on the control | Lands on "shutter" |
| 14.0 | "...before and after." | Compare | Cross-cut A-B-A-B, 3 s, 2 s, 1 s | Same framing |
| 31.0 | "You need to remember one thing." | Anticipate | J-cut: the next scene's ambience enters 0.5 s early | Handle taken from the clip head |
| 62.0 | "It took me a year to learn." | Feel time pass | Montage of 5 shots at 0.4 s | Same composition, distinct states |

Count: one smash, one cross-cut, one montage, two J/L, two inserts or action cuts: inside the dosage for a 90 s piece.
