---
name: edu-animation-script
description: "Turn an educational cartoon idea into an engine-ready script package: beat sheet with a time budget, numbered dialogue with action and picture notes, word-count and duration planning (about 2.3 spoken words per second), a dialogue.json that a timeline builder can read, a sources file, [NEW ART] flags, and a frozen text before voices. Use after you know the story or when rewriting a 60-90 second family science episode for a 2D vertical engine. For the creative craft (want, decision, consequence, humor, cast rules, review rubric) use character-led-science-script; for narrated explainers use edutainment-scripts."
---

# Educational animation script (engine-ready package)

This skill packages a script so that the next stages (prepare, direct, produce) can run without surprises. The *creative* rules live in [character-led-science-script](../character-led-science-script/SKILL.md); read them first. Here: how to write inside a 2D engine's limits, how to budget time, and what files to hand over.

## When to use / when not

- Use: a short vertical (9:16) episode of 60-90 s, recurring cast, a locked set, voices to be recorded **after** script approval.
- Do not use: long videos, news-style narration, or documented satire (see [documented-satire-edutainment](../documented-satire-edutainment/SKILL.md)); a series bible (see [animated-episode-story-development](../animated-episode-story-development/SKILL.md)).
- Next stage once voices exist: [edu-episode-prepare](../edu-episode-prepare/SKILL.md), or the orchestrator [edu-episode-express](../edu-episode-express/SKILL.md).

## Inputs and tools

- Episode brief and continuity ledger ([templates/edu-episode/episode-brief.md](../../templates/edu-episode/episode-brief.md)).
- [templates/edu-episode/dialogue.json](../../templates/edu-episode/dialogue.json), [script-review.md](../../templates/edu-episode/script-review.md), [sources.md](../../templates/edu-episode/sources.md).
- `python tools/edu-episode/build_timeline.py dialogue.json --estimate --srt captions.srt` : measures real takes (PCM WAV) or, with `--estimate`, gives a **labelled estimate** (words / 2.3 per second); warns for lines over 14 words; lays out chorus lines together; writes word-chunk captions; a line may carry `"start"` to pin it to a designed time and the file may carry `"total_duration"` to fix the episode length.
- Voice generation and pronunciation checks: [elevenlabs-voice](../elevenlabs-voice/SKILL.md), [voiceover-pronunciation-qa](../voiceover-pronunciation-qa/SKILL.md). Never regenerate a take to fix a typo; fix the text before recording.

## Measurement rules

| Item | Number | Status |
| --- | --- | --- |
| Pace | ~2.3 words/s including actions and pauses (measured on three produced episodes of one cast) | Measure your own cast; use as a default |
| Words for 60-65 s | ~140 | Observed |
| Words for 70-75 s | ~165 | Observed |
| Pause between lines | 0.15 s | Engine default in the source workflow |
| Tail after the last line | 0.3 s | same |
| Sign-off / dedication card | its own 3.0 s, exact text, outside the word budget | same |
| Lead before line 1 | 0.2 s so the hook is in second 0 | recommended |

## Procedure

1. **Read the brief and the ledger.** Note the human decisions in force (hook, confirmed gags, bans, sign-off text). They outrank this skill.
2. **Angles -> choice -> beat sheet** exactly as in [character-led-science-script](../character-led-science-script/SKILL.md) steps 0-2 (three angles, 6-8 blocks with seconds, at most four borrowed comedy devices).
3. **Write inside the engine** (next section) so the episode needs no new art unless you flag it.
4. **Write dialogue and action.** Number lines `01, 02, ...`. Each line: id, character, text, one-line action/picture note, intended seconds. Put sound ideas in a column ("clink when the lid shuts") so produce can turn them into cues.
5. **Review** with [script-review.md](../../templates/edu-episode/script-review.md) (evidence per question; two passes max).
6. **Punch-up**, then **freeze the text**.
7. **Build `dialogue.json`** and run `build_timeline.py --estimate`. Fix lines over 14 words only if the idea is really two ideas. Compare total words with the budget table.
8. **Write `SOURCES.md`**: claim -> open source -> scope of the demonstration. Label analogy / imagination / dramatization separately from fact. No dubious figures.
9. **Deliver** in a new versioned folder (`episode-NNN/script-vN/`), never overwriting:
   - `SCRIPT-vN.md`: beat sheet with seconds, numbered dialogue with action and picture notes, acting notes, review table, status.
   - `dialogue.json`, `SOURCES.md`, updated continuity ledger.
10. **Stop.** No voices before approval. After approval: record one take per line with the approved voices, then run prepare.

## Writing inside the engine

A 2D "bust + crayon scene" engine (the contract is generic: a character atlas of poses, a locked set, simple drawn objects, pure `render(t)`) can animate these **without new art**:
- the cast as busts with their atlas poses;
- up to ~5 vertical illustration scenes ("crayon" drawings made by code from simple strokes);
- simple code-drawn objects and any pieces already in your asset library;
- looks to camera and **one** punch zoom for the payoff (a heuristic that a later brief explicitly relaxed: motivated variety of shot size and perspective is welcome, roughly a visual change every ~3 s).

It **needs new art** (flag as `[NEW ART]` in the script, decided before voices): a new object or character, hands manipulating things, a different set, a contact the art cannot resolve. New pieces must be original ([edu-asset-design](../edu-asset-design/SKILL.md)).

Write physical actions in terms the engine resolves: pose pop, lean, object slide, appearance in crayon, cut to detail. Insertions (plug in, drop in, pour) are resolved with an ellipsis (reaction -> cut on the sound -> result already settled) unless the act is the fact the audience needs. Do not ask for body bounce by loudness or fast atlas changes to fake acting ([cartoon-motion-stability](../cartoon-motion-stability/SKILL.md)).

Voices: one take per line, never regenerated without being asked. A **chorus** (two voices at once) is two takes: ids `07a` and `07b` (the builder starts them together). A subtitle with no voice (a silent shout) has no take; mark `"silent": true` with `seconds`, and it becomes an extra italic caption.

## Montage / rhythm

Plan from the script: a shot per intention, cut every 2-3 s with a change of scale or perspective, cut ~0.12 s before the voice or in the measured pause (the builder gives phrase times). The payoff gets silence before it, one short line, a punch zoom and a hard cut to the sign-off. Detailed direction: [edu-episode-direct](../edu-episode-direct/SKILL.md).

## Sound design

In the script, list the visible actions that need a sound (entrance, thud on the table, "?" mark, crayon stroke, page, click, light, bounce, scribble). Do not put sound over important words. The dialog track is never edited. See [edu-episode-produce](../edu-episode-produce/SKILL.md).

## Review criteria

Same table as [character-led-science-script](../character-led-science-script/SKILL.md#review-criteria-pass--fail), plus:

| Check | Pass when |
| --- | --- |
| Package complete | script, dialogue.json, sources, ledger, [NEW ART] list exist in a new versioned folder |
| Budget | words within +-10 % of the table for the target length; estimate labelled as estimate |
| Frozen | status line says "text frozen on <date>"; changes after recording are written as caption deltas |
| Safe | no line gets its laugh from a represented person's support need |

## Proven vs experimental

- **Proven in production:** the numbered-line dialogue file feeding a timeline builder (the measured offset between recorded takes and the built timeline was under 1 ms on two episodes); the order angles -> beats -> dialogue -> review -> punch-up -> delivery; freezing text before voices; not generating voices before approval.
- **Experimental:** the word-per-second pace as a universal budget; the 14-word cap; "one zoom only".
- **Not verified:** that the budget produces the intended audience retention.

## Worked example (invented)

`dialogue.json` for a 20-second "can a plank carry a toy cart to the shelf?" cold open:

```json
{"version": "SCRIPT-v1", "pause": 0.15, "tail": 0.3,
 "lines": [
  {"id": "01", "character": "KID",     "text": "It's just one little step!", "path": "audio/01.wav"},
  {"id": "02", "character": "SHOWOFF", "text": "Watch. Full speed.",          "path": "audio/02.wav"},
  {"id": "03", "character": null, "text": "(silent gasp)", "silent": true, "seconds": 0.8},
  {"id": "04", "character": "KID",     "text": "Make the climb longer.",       "path": "audio/04.wav"}]}
```

`python tools/edu-episode/build_timeline.py dialogue.json --estimate --srt captions.srt` prints something like `4 lines, speech ends 7.3 s ... WARN line 04: ESTIMATED 1.3s (no take)` until the takes exist.
