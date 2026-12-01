# Review and acceptance

Nothing is good until it has been measured and then looked at. Measure first (a tool covers every frame), look second (contact sheets and strips), fix the common cause, measure again with the same tool. Tools: [`tools/edit-review/edit_review.py`](../../../tools/edit-review/edit_review.py), [`check.py`](../../../vendor/ffmpeg-skill/scripts/check.py), [`look.py`](../../../vendor/ffmpeg-skill/scripts/look.py), [earshot](../../../vendor/earshot/skills/earshot/SKILL.md) for sound you cannot hear. This page generalizes the frame-by-frame discipline of [code-animation-qa](../../code-animation-qa/SKILL.md) to recorded footage.

## 1. The three states

Never collapse them in a report.

1. **Implemented**: the source files and the export of the change exist.
2. **Verified**: a described coverage of the exact exported file was inspected or analyzed. Say what was sampled and what was played through.
3. **Approved**: a person approved that version and scope. A technical PASS never produces this. Publishing authorization is separate from approving the edit.

A PID, a lint pass, metadata or a script that did not run are not delivery. A synthetic test checks the code, not the emotion of a video. Say plainly when you could not listen ("I measured, I did not listen") or could not see.

## 2. Commands

```sh
# contact sheet: 12 tiles, or chosen times
python3 tools/edit-review/edit_review.py sheet export/final.mp4 --tiles 4x3 -o review/sheet.png
python3 tools/edit-review/edit_review.py sheet export/final.mp4 --at 0,0.5,1,2,3 -o review/opening.png
# 5 frames each side of each cut (use 10 for complex joins)
python3 tools/edit-review/edit_review.py strip export/final.mp4 --cuts 12.4,31.0,47.8 --before 10 --after 10 -o review/cut
# loudness, true peak, silences, black and frozen spans
python3 tools/edit-review/edit_review.py report export/final.mp4 --target-lufs -14 --max-true-peak -1.5 --json-out review/report.json
# platform conformance
python3 vendor/ffmpeg-skill/scripts/check.py export/final.mp4 --platform reels --content
```

## 3. What to look at, in order

1. **Metadata**: dimensions, fps, frame count, duration, tracks and channels versus the delivery spec.
2. **Decode**: no errors in new material; always verify the joins of any patched section.
3. **Opening**: first frame, 0 to 3 s frame by frame, the first spoken word, any impact sound; nothing over the mouth in the first 2.5 s and in the first frame of every face shot.
4. **Every cut**: strip of 5 to 10 frames each side. Look for a one-frame empty panel, a flash, a duplicated frame, a caption flashing over the wrong shot, a face cut off, a caption that did not move with the cut. A single screenshot misses these. A contact sheet alone does not detect shake or trails: play entry, middle and exit of masks, camera moves, overlays and transitions or inspect consecutive frames.
5. **Words whole**: transcribe the exported audio and compare the words at every cut with the raw take. A transcript is not proof: recognizers guess a clipped word correctly while a listener hears it broken. Listen to every join.
6. **Sync**: lips and sound at the start, middle and last minute at 1x. Matching frame count does not prove the right frames were chosen; compare cut frames against the raw.
7. **Color**: original and final at the same timestamp for each source, and at camera changes.
8. **Audio**: loudness range and integrated LUFS and true peak after final encoding; clipping per native channel (do not sum or resample to mono first: that produced false positives); dropouts; five timestamps listened (see [audio-workflow](../../audio-workflow/SKILL.md)).
9. **Text**: every on-screen word, name and number read at phone size; captions with contrast measured on the pixels behind them.
10. **Candidates, not verdicts**: black, freeze, scene-change and silence detectors produce candidates. An intentional black beat or a held title card is not a failure. Review context before promoting a candidate to a defect.

Timestamps that are reliable: decode the whole file or use a common sample clock for audio correlation (a fast AAC seek or an intermediate resample produced false offsets); use frame counts and presentation timestamps at joins; combine scene-change detection with frames to find cuts.

## 4. The work table

Keep one row per defect: `second → error → cause → fix → verified (yes/no, with what)`. Mark "verified" only when the tool no longer flags it and you saw it in a close crop. Fix the cause (a pad, a rule, a threshold), not the single frame. After each fix run the check on that stretch; run the full check at the end; send the full render only when the full check is clean. Deliver before/after with the same sheet times so the reviewer can compare.

Do not run a review pass and a long render at the same time on a small machine.

## 5. Gates for short-form edits

From the short-form kit's quality gates (**Upstream**); apply to the encoded final, not the project:

| Gate | Evidence | Fails when |
| --- | --- | --- |
| Reason to stay | In the first 3 s someone is convinced they need to watch to the end: specific benefit, open question, the payoff actually delivered | Attention without a reason to continue; promise not delivered |
| Rough edit | Three different openings tried on the same truthful speech, a moving rough cut reviewed before polishing | Chose by loudness; polished a predictable slideshow |
| Word timing | Words derived from the edit list, fresh ASR of the final audio, spot checks | Cut consonant, missing word, caption ahead of speech |
| Cadence | Shot durations and what each shot adds; no gap over about 2.2 s without a deliberate hold | Repeated template; same card reveal with different words |
| Layout | Hero frames at full size and phone scale | Face cropped, mouth covered, text outside safe zone |
| Motion | Consecutive frames across every transition | Black flash, one-frame pop, unexpected freeze |
| B-roll | Probed footage, enough source length at the chosen speed, selected interval reviewed | Still image with a zoom counted as B-roll; repeated scene |
| Sound | Actual listening where possible plus stem and mix measurements | Voice buried, loud whoosh on every cut, onset unaligned |
| Delivery | Each requested ratio composed and reviewed on its own; correct duration; fast-start MP4; hash | Wrong ratio, missing last syllable, stale export |

A validator should have negative controls: a caption shifted 0.3 s, a one-frame scene gap and an omitted word must fail the relevant check. Do not tune a check until it accepts the current output.

Entertainment judgment (would this viewer finish, where did they stop) is separate from technical QA, and its review modality must be stated. An AI "watch test" is a source of candidates only; it has hallucinated effects. A persona panel is more useful than a 1 to 10 score. Your own watch is the final gate: a lip-sync drift that every automated check missed was found by the creator.

## 6. Lessons that cost time (carry forward)

- Cutting a filler out of the middle of a phrase clips the neighbors; a pause there makes the clipped word sound muted.
- Download or copy the full file and cut locally; seeking over HTTP for a 3 s clip took 10+ minutes.
- Browser screen recorders capture CSS pixels, so high-density-display recordings come small; capture frame by frame when quality matters.
- Animate transforms (x, y, scale), not `top` or `left`.
- A dark caption box disappears on a dark background unless it has a thin light edge.
- Every note from a reviewer should become a permanent rule or check so it is never needed twice.
- A raw recording caps the edit: a clip with no hook and no call to action scores low however well it is cut. Script the hook before you record.
