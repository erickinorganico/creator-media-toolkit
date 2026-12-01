---
name: audio-workflow
description: "Clean, mix and finish audio for creator videos: dialogue cleanup and EQ, room tone and continuity, music beds with ducking, sound effects chosen by on-screen action and placed by their peak, loudness and true-peak targets, stems, and a five-timestamp listening review. Also covers finding sound effects and music with a verifiable license. Use after the picture edit is cut, or whenever voice, music, SFX or exported loudness needs work. For pronunciation of a synthetic voice pick voiceover-pronunciation-qa; for the whole recorded-footage edit pick professional-video-editing; for sound of a specific history-reel look pick history-reel-sound."
---

# Audio workflow for video

Make the dialogue clear, give the music and effects a job, and prove the exported file meets its target. Measuring is not listening: the report must say which one was done.

## Use it when / do not use it when

- Use it for dialogue cleanup, continuity, music and ducking, effects and foley, loudness, stems, and audio review of any video.
- Do not use it to choose a voice or fix a synthetic voice's pronunciation ([voiceover-pronunciation-qa](../voiceover-pronunciation-qa/SKILL.md)), to cut picture ([professional-video-editing](../professional-video-editing/SKILL.md), [intent-driven-cuts](../intent-driven-cuts/SKILL.md)), or to publish. Installing or reading this skill does not authorize spending money, downloading assets, publishing or installing packages.

## Evidence tags

**Proven**: recorded incident or delivered measurement in project sources. **Applied**: used on real pieces, approval not recorded. **Upstream**: documented by a pinned third-party tool. **Experimental / Not verified**.

## Inputs and tools

Inputs: the picture lock, the original audio (kept untouched), the brief (destination, loudness target, stems needed), and any approved voice, music and effects.

| Job | Tool |
| --- | --- |
| Voice clean-up, denoise, EQ, compressor, limiter, gate, music with ducking, fades | [`audio.py`](../../vendor/ffmpeg-skill/scripts/audio.py) |
| Two-pass loudness normalization or measurement | [`loudness.py`](../../vendor/ffmpeg-skill/scripts/loudness.py) |
| Platform loudness and true-peak check | [`check.py --platform`](../../vendor/ffmpeg-skill/scripts/check.py) |
| Sync of external audio to a camera | [`sync.py`](../../vendor/ffmpeg-skill/scripts/sync.py) |
| Whole-file report: LUFS, true peak, channel peaks, silences, black spans | [`tools/edit-review/edit_review.py report`](../../tools/edit-review/edit_review.py) |
| Listen, score, find where a sound peaks, make or choose effects | [earshot](../../vendor/earshot/skills/earshot/SKILL.md) (CLI and MCP) |
| DaVinci Resolve voice, music and effects rules | [voice-and-audio](../../vendor/video-editor-skills/skills/voice-and-audio/SKILL.md), [music-and-sound](../../vendor/video-editor-skills/skills/music-and-sound/SKILL.md) |
| Finding licensed effects and music, and downloading safely | [audio operations](references/audio-operations.md) |
| Recipes with commands | [mix recipes](references/mix-recipes.md) |
| Review table | [`templates/audio-review-log.csv`](../../templates/audio-review-log.csv) |

Open tools: FFmpeg and ffprobe; Python; librosa only if it is already in your environment (it gives tempo and onset candidates); do not install packages just for this.

## Procedure

1. **Tracks and originals.** Build separate dialogue, ambience, music and effects tracks. Keep the original recordings; cleanup must be revisable. Sync external audio and spot-check sync at both ends of long takes ([sync notes](../professional-video-editing/references/ingest-and-sync.md)). Work with the dry voice and stems when you may need to replace a bed or create musical silences.
2. **Diagnose before processing.** Check that left and right are not two different mics summed (a camera mic plus a lav gives comb filtering, the "underwater" sound: use one channel). Compare the spectrum of 20 s of speech: a clean voice has its 3 kHz and above band about 10 to 15 dB below the total; one measurement found about 22 dB below with most energy under 300 Hz, which meant a covered or badly placed mic. **Upstream.** Look for clipped consonants, harsh esses, pumping, gated tails, phase problems.
3. **Clip gain, then light cleanup.** Level clips first, then `audio.py --voice light` (high-pass 80 Hz plus gentle compression) or `--voice medium` (adds de-esser and denoise); use `--voice strong` only on bad material. Prefer light cleanup. Restore room tone between cuts so silence is not digital silence. A voice-isolation tool can help on talking clips; leave B-roll alone so natural sound stays. Starting EQ for a muffled voice: high-pass 80 Hz, minus 3 dB at 250 Hz (Q about 1.2), plus 3 dB at 3.5 kHz (Q about 1), plus 2 dB high shelf at 10 kHz. Apply the same EQ with paste-attributes (EQ only) so normalization gains survive. **Upstream.**
4. **Make dialogue the reference level.** Set voice intelligibility first, then everything else under it. Level every voice line to the same loudness and limit only the peaks; scaling a whole line down to fit its loudest peak made one line 5 dB quieter.
5. **Music.** Pick by mood and function; a darker, confident beat for claims and news, a lo-fi or chill groove for methods; search without vocals. Keep the bed about 11 dB under the voice (working range 9 to 14 dB); as a first guess 14 to 20 dB below the voice for narration-dense pieces, then adjust against the actual track. Duck under speech. With `audio.py`: `--music bed.mp3 --music-volume -18 --duck --duck-amount 12 --duck-attack 20 --duck-release 400 --music-fade-out 3`. For a vlog with B-roll, bake an envelope: full level (about -16 LUFS) on speech-free B-roll, about 14 dB lower under speech, rise 1.2 s starting about 0.9 s before the B-roll (inside the speaker's tail room), fall 1.0 s ending as the next sentence starts; 2.5 to 3 s crossfades between cues; name each rendered bed with a new version so an editor never serves a cached old file. **Upstream.** Keep one main bed or the explicit layers of the arrangement; do not stack older versions by accident. A volume curve does not replace an arrangement when the request is about composition. A new music direction needs a short, reviewable sample before long development, and a continuation is not a loop.
6. **Effects.** Most moments get none. Effects follow visible actions, not every cut: a soft air whoosh on a real spatial move, a damped tap when a logo lands, a dry click for small UI, paper for documents, one short warm tone for a check, a dry stop for an X. Avoid zaps, pitch-drop plops, sci-fi chirps and a whoosh on every cut. Vary the actual files for repeated items. In a reflective piece, literal foley (zipper for a bag, jet pass-by) read as cheesy; one soft untuned reversed riser that peaks exactly on the cut, about 10 dB under the music, quiet room tone only where it sets the place (about -37 LUFS, long fades), and the footage's own sound worked better. In a music-led motion video, two to five effects; a short stop of 0.15 to 0.5 s in the music before a reveal is the most common move. **Upstream.** Find where the event happens inside each file (its peak) and align that point with the frame: start the file at the target time minus its `peak_s`. A file name does not verify its content: audition it.
7. **Continuity and pauses.** Add room tone under cutaways. To insert a pause, shift everything after it: cues, captions, music and SFX, not just the voice. For sync checks compare a full decode on a common sample clock; fast-seek AAC and intermediate resampling produced false offsets. **Proven** (recorded measurement incident).
8. **Loudness and peaks.** Measure the exported file: duration, streams, sample rate, channels, integrated loudness, loudness range, true peak, per-channel clipping. Targets are the destination's, not universal: social video about -14 LUFS integrated with true peak at or below -1.5 dBTP (the same upstream kit's short-form skill aims around -16 LUFS and at or below -1 dBTP for the mix, while its playbook says -14 LUFS and -1.5 dBTP for the master: take the number your destination asks for); YouTube -14; podcast -16; broadcast -23 (EBU R128); DaVinci Resolve normalize with BS.1770-4 to -16 LKFS and -2.0 dBTP. Measure on the stereo delivery: a mono file reads about 3 dB lower and one reel shipped too loud because of it. Count clipping in native channels; do not sum or resample to mono first (false positives). Do not raise ambience or near-silence to a speech target: a clip at -40 LUFS or below is room tone, and raising it raises noise. After normalizing, check side effects: silent B-roll boosted into hiss (set back to 0 dB) and B-roll with music fighting the bed (pull down about 8 dB). Never fade the last spoken word. **Upstream** (targets) and **Proven** (measurement hazards).
9. **Review by ear on two systems.** Listen to the loudest passage and the quietest dialogue on headphones and on a small speaker. Check consonants, tails, clicks, loops, fades, mono compatibility. Numeric levels do not guarantee intelligibility.
10. **Deliver.** The final stereo mix, and stems when requested, with sample rate, channel layout and the version they match; keep the editable mix. Recheck the exported file after any caption replacement, retiming or audio-track swap.

## Measurement commands

```sh
# integrated loudness, loudness range, true peak (summary prints at the end)
ffmpeg -hide_banner -nostats -i master.mp4 -vn -af ebur128=peak=true -f null -
# EBU R128 two-pass numbers as JSON (analysis only; nothing is written)
ffmpeg -hide_banner -nostats -i master.mp4 -vn -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# per-channel peak in the file's native channels
ffmpeg -hide_banner -nostats -i master.mp4 -vn -af astats=measure_perchannel=Peak_level+Peak_count:measure_overall=none -f null -
# everything in one report
python3 tools/edit-review/edit_review.py report master.mp4 --target-lufs -14 --max-true-peak -1.5
```

Pick streams explicitly and send analysis to `-f null -` so no master is overwritten.

## Review: five timestamps

Fill [`templates/audio-review-log.csv`](../../templates/audio-review-log.csv) with five rows from the **exported** file: opening, voice entry, a transition or cut, the densest moment, the closing. For a 15 s test piece, spread them across its whole duration. Each row: exact second, event, what was checked, result, correction. If nobody has listened yet, say so; do not claim an approved listening review. Separate technical measurements from human or assisted listening. Measurements of LUFS, peak, clipping and silence do not prove prosody or emotional fit.

## Pass/fail

1. Integrated loudness within about 1 LU of the target and true peak under the ceiling on the final encode.
2. No channel peaks at or above about -0.1 dBFS (clipping candidate) unless a limiter is intentionally at the ceiling.
3. No pumping, gated tails or clicks at joins; room tone continuous.
4. Consonants of the key words audible in the densest passage on a small speaker.
5. Every effect has a visible cause or a reason; none on every cut.
6. Licenses and attribution complete for every third-party sound (see [audio operations](references/audio-operations.md)).
7. Sync verified on the delivered file at the start, middle and end.
8. The last spoken word is not faded.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Measuring sync on a full decode in a common sample clock, and counting clipping in native channels | Proven (recorded false offsets and false positives) |
| Final mux limiter plus gain to reach -14 LUFS (`volume=1dB,alimiter=limit=0.89` in one pipeline) | Applied |
| Bed level and ducking numbers (about 11 dB under voice, 14 dB under speech, envelope timings) | Upstream |
| Soft riser peaking on the cut instead of literal foley | Upstream (one creator's feedback) |
| Library search by public API with caching and license verification | Applied as a procedure; no delivered piece recorded |
| Using beat or onset detection to place cuts | Not verified; treat as candidates |
| Judging mix quality or emotion from numbers alone | Not valid |

## Worked example

A 60 s tutorial, voice recorded on a lav, destination vertical social video.

1. Tracks: voice, a quiet room tone, one lo-fi bed, three effects.
2. Voice: the spectrum shows the mic was under a jacket; apply the EQ recipe and `audio.py --voice light`.
3. Bed: -14 dB relative to voice reference, `--duck --duck-amount 12`; fade out 3 s on the bed only.
4. Effects: a dry click on each UI action, one soft riser peaking on the cut into the demo (file started at `cut_time - peak_s`).
5. Measure the export: -15.2 LUFS, true peak -0.4 dBTP, so apply a limiter with a -1.5 dBTP ceiling and gain to -14, then re-measure the encoded file: -14.1 LUFS, -1.6 dBTP.
6. Five listening rows at 0.4, 3.0, 22.5 (cut into demo), 41.0 (densest) and 58.0 (last word); one fix: a click at 22.5 removed by a 20 ms fade.
7. Deliver the mix, a stems folder with sample rate and layout noted, the review log.
