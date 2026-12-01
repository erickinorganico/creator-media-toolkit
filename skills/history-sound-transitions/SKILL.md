---
name: history-sound-transitions
description: "Design and audit cuts that have a narrative cause and a material sound (paper tear, page turn, ink spill, bars, punchline silences) for code-built collage or documentary reels made with Python and Pillow. Gives a shot table with a written cause per cut, a cue list tied to visible objects, five reusable transition functions, an executable audit (missing cause, missing material cue, whoosh quota, dead gaps over 3 s, no punchline silence) and a render-consistency check. Use when writing the shot and transition list and the mixer cue list, or when a video sounds like a whoosh on every cut or has dead beats longer than 3 s. For the voice, captions and music bed use history-reel-sound; for the picture composition use history-reel-edit."
---

# Transitions and sound with a cause

A cut should exist because the story needs it, and its sound should come from the object the viewer sees. This skill is the discipline (and the audit) for that, taken from a code-built documentary reel with 141 sound cues, a single whoosh, about -16 LUFS and a -4.1 dBFS peak, which passed its own audit with no failures.

## When to use / when not

Use it when:
- you are writing the shot table (what cut or transition goes where, and why) for a collage or documentary reel drawn in code;
- you are writing the mixer's cue list;
- a render "sounds like a whoosh on every cut" or has dead stretches of more than 3 s;
- a transition looks wrong or the same scene appears twice in different frames (see the render contract).

Pick a sibling instead when:
- you need the voice, word-by-word captions, music ducking and foley mix: [history-reel-sound](../history-reel-sound/SKILL.md);
- you need the whole reel from script to render: [history-reel-edit](../history-reel-edit/SKILL.md);
- you need cutout collage animation: [history-collage](../history-collage/SKILL.md);
- you are planning a general fast-paced edit rather than a paper-material one: [fast-paced-retention-editing](../fast-paced-retention-editing/SKILL.md) and [intent-driven-cuts](../intent-driven-cuts/SKILL.md).

## Inputs and tools

- A Python module (here called `scenes.py`) with `draw(t, with_captions)` returning a Pillow image and `SHOTS = [(t0, fn, kind, duration, cause), ...]`.
- Word timings of the approved voice (so `t0` is anchored to words).
- The mixer's cue list as JSON: `{"cues": [{"t": 12.4, "src": "paper-tear", "why": "..."}], "music": {"sections": [{"start": 0, "end": 9.5, "gain_db": -22}]}}`.
- Scripts in this skill (Python 3.10+, Pillow, numpy): `scripts/transitions.py`, `scripts/audit_cut_sound.py`, `scripts/render_contract_qa.py`.
- Real sound sources: your own recordings or CC0 libraries such as [`vendor/barty-motion-graphics`](../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md); frame-synced SFX with [`vendor/earshot`](../../vendor/earshot/).

## Procedure

### 1. Every shot declares its cause

`SHOTS = [(t0, fn, kind, duration, cause)]`, with `t0` anchored to words of the timeline (a helper such as `wt(paragraph, 'word', default)`), never to seconds typed by hand. If you cannot write the cause in one line, the cut is surplus.

| Kind | When | Sound |
| --- | --- | --- |
| cut | someone is named or the punchline arrives; an object appears | that object's own sound (a flash is a click, a spotlight is a filtered hit) |
| tear | jump in time or place ("Years later...", a new country, a new date) | real paper tear (CC0) at t0 |
| push | consequence ("So he studied...") | paper swish |
| page | the same document continues (notebooks, a mission) | paper swish |
| ink | the spiritual or the writing spills | pencil, or nothing |
| bars | imprisonment | low mallet (playback rate about 0.55, low-pass at 2.5 kHz) plus a hit |
| pale | respectful silence or a dry punchline | music at -40 dB; at most one breath |

Do not repeat the same non-cut kind in two consecutive shots. A whoosh belongs to something that moves fast in frame (a hand of smoke pulling a billiard cue out), chosen by the action and not by a quota; in the reference piece there was exactly one.

### 2. Write the cue list from the image

Each cue is **visible object + action + reason**, for example `cue(t, 'pan', -9, 'the manual falls on the paper', pan, rate, lowpass)`. When you lack a recording, compose it and declare it (billiards is a sharp click plus wood; iron is a low mallet plus hit). Use deterministic micro-variation (a hash of the cue, not random numbers) so reruns match.

Music: sections with a cause; silences at -40 dB after punchlines; **no music** at the death of a victim (the humour should aim at the person who decides, not at the victim). Ducking is about -11 dB under the voice. The voice is never processed.

### 3. Build transitions that match the material

`scripts/transitions.py` provides `tear`, `push`, `page`, `ink` and `bars`: each takes `old` and `new` RGBA images of the same size and `p` from 0 to 1, deterministic. Colours (`INK`, `PAPER`) are module constants; change them to your palette.

```sh
python scripts/transitions.py --demo strip.jpg
```

Open the strip and look at the midpoint column (p = 0.5): a transition whose middle frame looks broken will look broken in the video.

### 4. Run the audit

```sh
python scripts/audit_cut_sound.py --project path/to/project --mix evidence/mix.json --out evidence/audit.json
```

It exits with code 1 if a shot has no cause; a material transition has no cue of its material within 0.15 s; whoosh is over 10 percent of cues; there is a gap over 3 s with no cue and no cut (outside declared music silences); or there is no music silence at all. Change the material map with `--material-map map.json` (`{"tear": ["paper-tear"], ...}`) to match your cue names.

In the reference piece the first pass failed with six gaps between 29 and 128 s. Three were actions without sound (wisps of smoke, a character entering, a second character appearing). Three were **missing visual beats**: a static document sheet, an ascent with no change, an animal held still for 3.4 s. The fix was to add action to the scene first and then its cue. A gap is a symptom of the image, not only of the audio.

### 5. Check the render contract

```sh
python scripts/render_contract_qa.py --project path/to/project --times 0.4,51.3,130.5 --max-shots 8 --out evidence/qa-contract.json
```

Checks that painting on a returned frame does not corrupt the next one, that frames are order-independent, that every transition's start, midpoint and end render without exception or an almost-empty frame, that no shot exceeds 3 s and that no caption group has more than 3 words. It also estimates render time. Details and the cache rules: [render consistency](references/render-consistency.md). It does not replace looking at frames.

### 6. New sound: real first, voice intact

- The approved narration is not edited, trimmed or re-synthesized; verify its hash in the mix report. Ducking applies to music and SFX only.
- A semantic cue is a timeline word plus a visible contact (the exact drawing where the hand touches the object).
- New foley comes from a real local recording with source, licence and hash recorded next to it. In one reference piece 153 of 200 cues (76.5 percent) were synthetic recipes; they stayed in as background and were **not** relabelled as recordings. If no recording exists, write "synthetic recipe" in the cue's reason and list what is missing. Do not download sounds without checking their licence.
- Export separate stems (voice, music, SFX) with hashes.

## Review criteria (pass/fail)

1. `audit_cut_sound.py` exits 0 and the report is saved.
2. `render_contract_qa.py` exits 0 on at least three times of your choice.
3. A transition sample sheet at p = 0.5 was opened and checked.
4. No identical whoosh or swish on every cut; each non-cut transition has its material cue.
5. Every punchline has air: no music over the last word of the joke.
6. No gag or comic effect over a victim's death.
7. Frames extracted from the exported MP4 show no empty or doubled-scene frames, and the first and last seconds were looked at.
8. Loudness and peak measured on the final export (the reference piece: about -16 LUFS, peak -4.1 dBFS; use -14 LUFS if you publish to social with a limiter).

## Proven vs experimental

| Technique | Status |
| --- | --- |
| Shot table with a written cause; cue list from visible objects; audit with 0 failures after fixing the gaps | Proven in production (a finished documentary reel; the audit was executed and its failures fixed). |
| Five transition functions | Proven in production (used in that piece); their general value on other styles is Not verified. |
| Whoosh quota under 10 percent and the 3 s gap rule | Experimental: thresholds set from one piece and a preference, not from viewer data. |
| Render contract with cache copy and seek test | Proven in production as a bug fix; it does not prove the aesthetics. |
| Synthetic foley recipes | Proven as a fallback (used for 76.5 percent of cues in a second piece); recorded sources remain the preferred option. |
| Effect on retention or on audience approval | Not verified. |

## Worked example (invented): a 20 s piece about a lost letter

| t0 | Shot | Kind | Cause | Sound |
| --- | --- | --- | --- | --- |
| 0.0 | letter on a table | cut | the object named at the first word | paper handling |
| 4.2 | the same letter in a different city | tear | jump in place at "Three weeks later" | paper tear at 4.2 s |
| 9.0 | the next page of the letter | page | the same document continues | paper swish |
| 14.5 | the reply arrives, one word on the page | pale | dry punchline: "Nope." | music to -40 dB for 1 s |
| 17.0 | closing frame | cut | callback to the first frame | table knock |

Cue list: one cue per row above plus ambient room tone; no whoosh. Run the audit: with the paper tear missing at 4.2 s it fails with "no cue from ['paper-tear'] within 0.15s"; add it and it passes.

## More detail

- [Render consistency](references/render-consistency.md) (cache copy rule, zero-size inputs, frozen sources)
- [Sound design by intent](../fast-paced-retention-editing/references/sound-design-by-intent.md) (levels, silence, mix, loudness)
