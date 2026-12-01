---
name: history-sound-transitions
description: Designs and audits cuts with a narrative cause and their material sound (paper, page, ink, bars, punchline silences) in Python/Pillow pieces for the history channel. Use this when writing the shot/transition list and the mixer's cue list, or when a video "sounds like a whoosh on every cut" or has dead beats longer than 3 s.
---
# Transitions and sound with a cause

Extracted from Madero R1 (`obra/escenas.py` SHOTS + `transition()`, `obra/mezclar.py`; `obra` is the piece's work folder). Proven: `evidence/MEZCLA-R1.json` (141 cues, 1 whoosh, −16 LUFS, peak −4.1 dBFS) and `revision/AUDITORIA-CORTES-SONIDO.json` (0 failures).

## 1. Every shot declares its cause
`SHOTS=[(t0, fn, tipo, duración, causa)]` (start time, function, type, duration, cause), with `t0` anchored to words of the timeline (`wt(párrafo,'palabra',default)`), never to copied seconds. If you cannot write the cause in one line, the cut is surplus.

| type | when (Madero example) | sound |
|---|---|---|
| cut | someone is named or the punchline arrives («Victoriano Huerta», «billar», Luismi gag) | that of the object that appears (flash = click, spotlight = filtered hit) |
| tear | jump in time or place («Después vinieron…», Francia, 1913) | `papel` (real CC0 tearing) |
| push | consequence («Así que estudió…») | `paper-swish` |
| page | the same document continues (notebooks, mission) | `paper-swish` |
| ink | the spiritual/the writing spills | pencil or nothing |
| bars | imprisonment | low `mallet` (rate .55, LP 2.5 kHz) + `hit` |
| pale | respectful silence or dry punchline (22 de febrero, «Chale.») | music at −40 dB; at most a breath |

Do not repeat the same non-cut type in two consecutive shots. Use a whoosh when something moves fast in frame, according to the action and with no fixed quota. Madero used one for the smoke hand that pulls out the cue stick; it is an example, not a universal limit.

## 2. Cue list from the image
Each cue = visible object + action + reason (`cue(t,'pan',-9,'el MANUAL ESPÍRITA cae sobre el papel',pan,rate,lp)`). When the recording is missing, compose it and declare it (billiards = sharp click + wood; iron = low mallet + hit). Deterministic micro-variation (crc32), not randomness.
Music: sections with a cause; silences at −40 dB after punchlines («pendejo», «cabrón», «Chale») and NO music at the death of Madero and Pino Suárez (the humor aims at the one who decides, not at the victim). Ducking −11 dB under the voice; the voice is not touched.

## 3. Executable audit
`python scripts/auditar_cortes_sonido.py --obra <pieza>/obra --mezcla <pieza>/evidence/MEZCLA-*.json --out revision/AUDITORIA-CORTES-SONIDO.json` → exit 1 if: a shot has no cause; a material transition lacks its cue within ±0.15 s; whoosh >10 %; a gap >3 s with no cue or cut outside declared silences; no punchline silence at all.
Madero before/after: the first pass failed with 6 gaps (29.0, 42.6, 49.5, 110.5, 120.8, 127.7 s). Three were actions without sound (wisps, Madero's entrance, Wilson); three were **missing visual beats** (a static communications sheet, an ascent with no change, an axolotl still for 3.4 s): action was added in escenas.py and then its cue. The gap is a symptom of the image, not only of the audio.

## 4. Reusable transitions
`scripts/transiciones.py` (tear, push, page, ink, bars; RGBA of the same size, p 0..1). Test: `python transiciones.py --demo tira.jpg` and open it.

## Reject if
- an identical whoosh/swish on every cut; a transition that does not match the material;
- a punchline with no air (music over the last word of the joke);
- a gag or comic effect over the death of a victim;
- the audit fails, or a sheet of transition samples at the midpoint (p≈0.5) was not opened.

## Render consistency
Before exporting, apply [the control of cache and frozen fonts](references/render-consistente.md) and `scripts/qa_seek.py`. It came from the cross-contamination between scenes detected in Madero; it does not replace visual review.

## Render and cache contract (replaces qa_seek.py)
`python scripts/qa_render_contrato.py --obra <pieza>/obra --times <3 tiempos propios> --max-shots 8 --out evidence/QA-CONTRATO.json` (`<3 tiempos propios>` = 3 times of your own). Deterministic local cache: `lru_cache` by drawing index (12 fps) and `draw()` returns `.copy()`; to invalidate = change the source (the report stores the sha of *.py); freeze hashes before exporting in parallel. The benchmark measures transition frames (double scene) and overestimates: Guerrero 13.7 min estimated vs 8.1 min real with 3 workers.

## New sound: real first, voice intact
- The approved narration is not edited, trimmed, or re-synthesized; verify its sha in the mix report. Ducking applies to music/SFX, never to the voice.
- Semantic cue = timeline word + visible contact (the exact drawing where the hand touches the object).
- New foley: a real local recording with source, license, and sha (format `FOLEY-origen-*.json`). Guerrero R1: 153/200 cues (76.5 %) were synthetic recipes; they are kept as background and are NOT relabeled as recordings. If a local recording is missing, declare `receta sintética` ("synthetic recipe") in `why` and list what is missing; do not download without authorization.
- Separate stems (voice, music, SFX) with sha.
