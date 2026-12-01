---
name: character-led-science-script
description: "Write a short educational cartoon where a character wants something, makes a costly decision that leaves a material trace, and then uses a verified science idea to get out of (or understand) the mess. Includes the humor core, cast rules, originality rules for characters and props, a source file, and an evidence-based review rubric. Use for 60-90 second family science episodes with recurring characters. For packaging a locked script into engine files, timing and deliverables use edu-animation-script; for the series bible use animated-episode-story-development; for narrated explainers with no cast use edutainment-scripts."
---

# Character-led science script

An episode is not "question -> answer -> question". It is **someone who wants something, a decision of theirs (made because of who they are) that complicates things, and a material consequence on screen**. The science is the tool that gets them out of it, or the thing that caused it.

## When to use / when not

| Situation | Use |
| --- | --- |
| New or rewritten script for a short science episode with a recurring cast | this skill |
| The script is approved and you need `dialogue.json`, timings, sources, new-art flags, deliverable folder | [edu-animation-script](../edu-animation-script/SKILL.md) |
| Cast, world rules, continuity ledger, premise angles before any dialogue | [animated-episode-story-development](../animated-episode-story-development/SKILL.md) |
| One narrator or host explaining a topic with jokes (no ensemble) | [edutainment-scripts](../edutainment-scripts/SKILL.md) |
| Satire that must be factually documented (history, institutions) | [documented-satire-edutainment](../documented-satire-edutainment/SKILL.md) |
| Ego-versus-ego sketch, deadpan absurdity, authority that backfires | [sketch-comedy-scripts](../sketch-comedy-scripts/SKILL.md) and [absurd-character-comedy](../absurd-character-comedy/SKILL.md) |
| Shots, acting and camera after the script is locked | [edu-episode-direct](../edu-episode-direct/SKILL.md) |

## Inputs and tools

- The episode brief ([templates/edu-episode/episode-brief.md](../../templates/edu-episode/episode-brief.md)): audience, human decisions in force, cast, set, forbidden items.
- A source note ([templates/edu-episode/sources.md](../../templates/edu-episode/sources.md)) with an open, citable source per scientific claim.
- The latest approved script of the same series (to read its continuity ledger).
- [templates/edu-episode/script-review.md](../../templates/edu-episode/script-review.md) for the review pass.
- Optional: `python tools/edu-episode/build_timeline.py dialogue.json --estimate` to get a labelled word-count time estimate before any voice exists.

Latest human instruction always outranks this skill. If the owner of the series says "keep this exact hook and improve only the ending", do exactly that.

## Procedure

### 0. Frame the lesson (10 min)
1. Pick **one observable principle** and **one audience misconception** about it.
2. Write: audience age band, words they already know, one verified source, and the **concept you will leave for a later episode**.
3. Write the one sentence the viewer will be able to say afterwards.

### 1. Three angles, pick one
Write three different situations for the topic. For each: who wants what; what complicates it; the costly choice; the payoff. Choose the one with the most *play* and say why in one line. Skip this step if the owner already chose a situation.

### 2. Beat sheet with a time budget
6-8 blocks with provisional seconds. For a 60-80 s episode use roughly 140 spoken words for 60-65 s and 165 words for 70-75 s (an observed pace of about 2.3 words per second *including actions*; measure your own cast, it is not a law). Beats:

1. **Situation with a want (0-8 s).** The first image is already a visible problem someone wants to solve or win. The hook is **about the episode's topic** and is understandable on a muted feed with no context; meta-jokes about the format go to the middle or the end. Never open with a definition or "did you know...".
2. **Choice with a cost.** Someone decides something because of their personality (pride, affection, wanting to win). The decision leaves a **material trace** (a moved object, a promise, a stain).
3. **Science enters as tool or obstacle.** The explanation answers what the problem needs *right now*, not a syllabus. **Maximum 3 science ideas**, each one changing something in the situation.
4. **Escalation of 2-3 hits of the same game.** What is at risk, the scale, the audience in front of whom someone is exposed, or the function of the object goes up. Not the volume.
5. **Turn or rectification.** The know-it-all rectifies for real once they understand, without losing their drive. Affection becomes a concrete action: lend, repair, hold, admit.
6. **Payoff that pays something prepared.** An object or phrase from the opening returns with **another function**. Silence before it, one short line, one punch zoom, hard cut.

### 3. Dialogue and action
- Every line **does** something: persuade, boast without admitting it, hide, set a condition, ask for help, give in, correct. "Being sarcastic" is not an action.
- Short for the ear: roughly 14 words or fewer per line, one idea per line. Do not cut a natural intention just to hit 14. Delete any line that explains the joke.
- Write the **picture**: each comic moment has visible action (what the character sees, tries to keep, decides). At least **2 moments work with no line at all**.
- Before every surprise note: what the audience knows, what each character knows, what stops them seeing it.
- Mark each scientific statement as **fact / character's belief / imagination or analogy**. Analogies are said as analogies.
- Cast: nobody has a fixed post. See rules below.

### 4. Review with evidence
Fill [script-review.md](../../templates/edu-episode/script-review.md). Every question needs the line or moment that proves it. No evidence means rewrite; maximum two passes. Details and eight test cases in [references/review-and-cases.md](references/review-and-cases.md).

### 5. Punch-up pass
Underline the action verb of each line; cut setups that connect to nothing; move the key word to the end of the line; find the shortest version of each payoff.

### 6. Hand-off
New folder per version (never overwrite): `SCRIPT-vN.md` (beat sheet with seconds, dialogue with action and picture notes, acting notes, review table, status), `dialogue.json` (see [edu-animation-script](../edu-animation-script/SKILL.md)), `SOURCES.md`, and the continuity ledger updated with the devices you spent. **Freeze the text before any voice is recorded**: if the script changes after recording, captions must follow what was recorded. Do not generate voices until the script is approved.

## Cast rules (they apply to any ensemble)

- **The know-it-all** is very arrogant: asserts before checking, defends the position, watches the result, rectifies *for real*. Can also be right and helpful. Being wrong in every line is a failure.
- **The curious one** asks about what matters to them, but also observes, proposes tests, decides, boasts, jokes. If the curious character has a support need (a represented autistic or otherwise neurodivergent character, for example), the need (a pause, clarity, a quieter sound) is **never the target of the joke** and is not a flaw the story must cure. The laugh may come from their pride, strategy or opinion.
- **The expert** (adult, mentor, narrator-on-screen) is not an encyclopedia. Their wish is to let the others discover it; their flaw, when it shows, is clinging to a prepared explanation after the question has changed. At least one moment where they **want** something rather than inform.
- **Names test:** read the dialogue with the names removed. Each line must have a reason to belong to that character. Avoid the permanent split "she is wrong / he asks / the adult answers".
- Props (plush toys, etc.) do not speak; they slide, fall, get used.

## Humor core

Full mechanism list with examples in [references/humor-toolkit.md](references/humor-toolkit.md). The seven that carry most episodes:
1. **Pretension costs work**: wanting to look expert forces preparing, hiding, insisting, rebuilding. A smug line with no cost is not enough.
2. **The inconvenient object takes territory**: the remedy invades the space while the character keeps their public face.
3. **The space remembers**: when you return from an illustration scene, the table keeps what happened. Nothing resets to zero.
4. **Reveal with an everyday cause**: the picture removes information, then returns it with a small explanation.
5. **Affection does not erase personality**: whoever repairs is still proud; the behavior that caused the problem reappears inside the repair.
6. **A small silliness held with total conviction**: nobody knows it is funny; everybody is trying to get something.
7. **Double reading from one base**: the child sees the tangle with the object; the adult sees the prestige maneuver. Neither needs an outside reference.

Do not copy characters, voices, catchphrases or lines of any reference show. Use the mechanism.

## Original characters and props (non-negotiable)

- Only **original designs**. Do not draw characters, designs or props that belong to someone else, not even "redrawn in our style" or with a changed color, hat or gender, even if the user supplies the reference. Offer an original piece that does the same story job with the requested changes.
- Generic things are fine: a chess piece, a stone, a jar, a lantern, a forest.
- Anything the current art kit cannot draw (a new object, hands manipulating things, a different set) is marked **[NEW ART]** in the script so it is decided *before* voices are recorded. See [edu-asset-design](../edu-asset-design/SKILL.md).
- Insertions (plug in, pour, put in) are resolved with an ellipsis (reaction shot, cut on the sound, result already settled) only if the audience does not need to see the act to understand the fact.

## Review criteria (pass / fail)

| Check | Pass when |
| --- | --- |
| Hook | You can describe the first frame, who wants what, and it is about the topic |
| Causality | Attempt A causes B, B forces another decision; removing any beat breaks something |
| Agency | Each character does something the others did not, at least once |
| Science | One central idea plus at most two supports; every character belief that is false is corrected on screen by result and/or one short line |
| Analogy | You can say what maps to what and where it stops working |
| Payoff | You can name the object/condition from the opening that is cashed at the end |
| Length | Spoken words and estimated seconds inside the brief; estimates are labelled estimates until real takes exist |
| Silence | At least two beats play with no dialogue |
| Repetition | No device repeated from the continuity ledger unless it changes function |

## Proven vs experimental

- **Proven in production:** the want -> decision -> material consequence structure; the six-beat engine (three episodes were produced and delivered for human review with it; the third needed one human correction: the hook must be about the topic, not the format); the 2.3 words/second observation (measured on those episodes); evidence-based review instead of invented scores; the continuity ledger.
- **Proven as a counter-example:** a draft built as "question -> answer -> question" with a rigid triad of roles and nothing changing on the table was rejected; what survived was an affectionate prop that changed meaning and a genuine rectification.
- **Experimental / heuristic:** the 14-word cap, "one punch zoom", "max 3 science ideas", "max 2 review passes" are working heuristics. A later draft that followed the rigid rules too literally was still rejected on opening and tone, so treat them as defaults you may override with a reason.
- **Not verified:** mechanisms taken from a feature film sequel are from general knowledge of the film, not from a viewing or study. Comedy manuals describe mechanisms; they do not certify quotes, facts, or audience results.

## Worked example (invented)

*Topic:* light is not a stuff you can store. *Misconception:* "daylight can be saved in a jar for the night".

| Block | What happens | Device |
| --- | --- | --- |
| 0-6 s | Mina screws a lid on a jar on the sunny sill: "I'm saving today's light for the party." The curious friend watches the jar. | want + decision; hook is the topic |
| 6-18 s | She hides the jar under a blanket "so the light sleeps". Friend asks why it needs sleep; she answers with total conviction. | pretension costs work; silly belief held seriously |
| 18-30 s | Dusk. Blanket off: dark jar. She blames the lid. Friend checks the lamp cord: unplugged, which is why the room is dark. | reveal with everyday cause; space remembers (blanket pile) |
| 30-50 s | Expert crayon-drawing: light comes from a *source*, moves, stops when blocked. Mina corrects herself for real and proposes a better test: jar over the lamp. | science as tool; 2 ideas |
| 50-65 s | Lamp on, jar glows. She says "I saved it" and takes credit; friend lets her. Cut to the party: the jar is now a lampshade. | payoff: jar returns with another function |

Silent beats: the blanket-off reveal and the lampshade shot. Facts: light needs a source (sourced); belief: light is storable (corrected by the dark jar); imagination: the crayon drawing of rays (said as a drawing).
