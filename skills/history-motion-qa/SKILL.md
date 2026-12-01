---
name: history-motion-qa
description: Read-only QA of a narrated motion-graphics or collage video before handoff. Checks composition and motion defects in sampled frames (ghost alpha, cut limbs, z-order, entrances/exits), captions against the literal script, voice/tail integrity, loudness and peaks, streams and the delivery receipt. Use after a render or mix and before delivering; it does not edit the piece and is not an aesthetic approval.
---

# Historical motion QA

Inspect and report; do not edit creative sources. Send findings to the piece's author. Use the same thresholds the brief or channel set; the ones below are this channel's defaults.

## 1. Automatic technical checks
```
python -I scripts/qa_entrega.py --mp4 <final.mp4> --srt <subs.srt> --guion <script.txt> \
    --voz <voice> --max-words 3 --frames <t1,t2,...> --out <qa_dir>
```
This checks:
- the SRT's text is the script word for word, no cue has more than N words, and cues neither overlap nor overrun the video;
- the MP4 has an audio track, the video is not shorter than the voice, the tail is not excessive, and the true peak is ≤ -1 dBFS;
- loudness, measured and reported;
- frames and a contact sheet are extracted.

Exit code 1 on a failure. Tested on NUE-016 V9 with a pass and with a negative case (4 words plus a figure substituted for words).

## 2. Composition and motion (read the images)
Choose times that matter, not a uniform grid: each new action, the **midpoint** of every entrance and exit (pop, flight, slide), every transition, the first and last 0.5 s, and the close. Look at them in [references/checklist.md](references/checklist.md). The CTA defect in NUE-016 slipped through a 1 fps sheet and only showed up mid-entrance.

## 3. Sound
- Voice intact (no new takes, no speed changes) and intelligible over the SFX: listen with local ASR (e.g. faster-whisper on CPU) and compare it with the script.
- Earshot locally: `measure` and `timeline`; `realness` if there is doubt about the sources. Run it once per file and reuse the outputs; do not repeat it in a loop.
- Each SFX has a source, author, licence read from its page, and a trim.
- Earshot scorecards benchmarked on launch films are a partial reference for narration. Report them with that limit.

## 4. Delivery
- Codec, size, fps, duration, number of channels and SHA-256 of the exact file delivered.
- If there is an upload: run the local cleaner on the file and produce the receipt (path + hash) **before** any upload. Never delete originals. This skill does not upload, publish or schedule.

## Report
Write `qa.json` plus a short note saying what was seen (paths of the sheets read), what was measured, what was **not** checked, and who must decide on the aesthetics. Never claim it "sounds good" or "looks professional" without a measurement or a human review.
