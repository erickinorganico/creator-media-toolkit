---
name: auditable-local-transcription
description: "Transcribe recordings on your own machine with word timestamps and an audit trail: clean mono audio, one or more local speech engines, chunking with overlap, hashes and settings recorded, differences against a script or reviewed text, and honest labels for what was and was not listened to. Use for dialogue logging, caption and cut preparation, noisy or multi-speaker audio, and checking doubtful words. For a synthetic voice's pronunciation pick voiceover-pronunciation-qa; for cutting from the transcript pick professional-video-editing."
---

# Auditable local transcription

A transcript is evidence only if you can say where it came from, which engine and settings made it, what was changed, and who listened. This skill keeps audio on your machine and keeps every attempt traceable. It never turns a recognizer's output into a verified quotation.

## Use it when / do not use it when

- Use it to produce word-timed transcripts for editing and captions, to improve noisy recordings, to compare engines on doubtful passages, and to verify a final render's words.
- Do not use it as proof of what someone said (testimony, legal use) without a human listening reference. Do not use cloud services for private audio without approval; if you choose one, explain the upload and the cost first.
- Siblings: [professional-video-editing](../professional-video-editing/SKILL.md) (uses the transcript to cut), [voiceover-pronunciation-qa](../voiceover-pronunciation-qa/SKILL.md) (TTS takes), [audio-workflow](../audio-workflow/SKILL.md).

## Evidence tags

**Applied**: used on real work in the project logs, results pending human review. **Upstream**: documented by a pinned tool. **Experimental / Not verified**.

## Inputs and tools

- The original recording (never modified), channels or microphones if there are several, the language(s), the script if there is one.
- A local engine: whisper.cpp, faster-whisper, openai-whisper, Parakeet (parakeet-mlx, parakeet.cpp) or another. [`vendor/ffmpeg-skill`](../../vendor/ffmpeg-skill/SKILL.md) can drive them for you: `caption.py --transcribe` and `silence.py --transcribe --engine {auto,parakeet-mlx,parakeet.cpp,whisper.cpp,faster-whisper,openai-whisper} --model NAME` write word timings locally. Parakeet is chosen first for English when installed, otherwise Whisper. **Upstream.**
- [`tools/transcript-audit/transcript_audit.py`](../../tools/transcript-audit/transcript_audit.py): `record` (hash, duration and settings of a run), `chunks` (overlapping chunk plan), `audit` (differences against a reference, encoding damage). Stdlib only.
- FFmpeg and ffprobe.

## Procedure

1. **Preserve and describe the source.** Keep the original audio and video untouched. Record filename, duration and SHA-256: `python3 tools/transcript-audit/transcript_audit.py record talk.mp4 --engine "whisper.cpp 1.7" --model ggml-large-v3.bin --language auto -o runs/talk.run1.json --output runs/talk.run1.txt`. Keep every attempt and its hash; a recipe change is a new version and earlier results stay.
2. **Prepare clean mono audio.** `ffmpeg -i recording.mp4 -vn -ac 1 -ar 16000 speech.wav`. With several microphones or channels, extract each channel separately first (`-af "pan=mono|c0=c0"` for the first channel) and compare them: one channel can be clean when the mix is not.
3. **Compare before you clean.** Run the engine on the original audio, on each channel and on windows. Cleaning and source separation can erase phonemes, and separated components can mix or swap speakers: they never identify a person. Names in a catalog do not identify voices.
4. **Run one or more engines.** Run sequentially so GPU memory is freed between models; run offline with local weights (check the weights' hash). Record engine version, model and language setting. A language left at its default can force the wrong language (a default of English decodes any speech as English): set it explicitly. Use no-context decoding for whisper.cpp (`-mc 0`): a hallucinated line stays in context and can repeat to the end of the file (one case repeated one sentence about 300 times and lost about 7 minutes of speech). **Upstream.**
5. **Long recordings: chunk with overlap.** `python3 tools/transcript-audit/transcript_audit.py chunks --duration 3600 --chunk 600 --overlap 5` prints start offsets and the ffmpeg command for each chunk. Add each chunk's start to its timestamps, keep only one side's words in each overlap, and check every join for duplicated or omitted words. Overlapping windows are not concatenated and are not exact word marks.
6. **Diagnose when it keeps failing.** A voice-activity filter that keeps only a few seconds does not prove there is no speech; compare the run without the filter against the separated channels (it can get worse by repeating text). Try a third engine. Neither agreement among engines nor a timestamp validates words. Parakeet times are token points, not certified word intervals. For passages where the filter kept something but less than half the audio, make windows of 8 s per channel with 1 s overlap, trim the PCM without altering samples, keep the window's own times, and never concatenate those texts or turn them into verified quotations. **Applied.**
7. **Audit against a reference.** If there is a script or a reviewed transcript: `python3 tools/transcript-audit/transcript_audit.py audit --reference script.txt --asr run1.json -o qa.json`. It blocks on encoding damage (replacement characters, soft hyphens, mojibake) and lists word differences with their positions. Its status is always `NEEDS_LISTENING` or worse: a match does not prove the words were spoken cleanly (a recognizer can auto-correct a slip).
8. **Listen.** Open each flagged passage with context. Do not fill a transcript with the words you expect so that it passes. Do not use a text model to complete a passage by plausibility. If you have not listened through a real capability, do not say you did; present the differences and the pending passages, and do not invent `[inaudible]` spans with exact times from a failed alignment.
9. **Write the final transcript.** Keep who checked it, when, which interval, and the changes against each attempt. Use `[inaudible]` or `[crosstalk]` only where your listening supports it. Keep interpretation separate from the verbatim text. Keep the verbatim transcript, the timestamps and unresolved passages apart from any edited captions.
10. **Hand off.** For cutting: word times end 40 to 80 ms before the consonant has decayed, so cut after the word fully decays. For captions: show clean text (no stutters or fillers), check names and numbers. After rendering, re-transcribe the exported audio and compare the words at every cut with the raw take.

## Local and private by default

Inference should block network connections and use local weights. Model downloaders are separate install operations and must not send audio. A first run of some engines downloads model weights; say so, and never describe that run as fully offline. If a loopback page serves audio for review, bind it to loopback only.

## Review criteria (pass/fail)

1. Source hash, duration, engine, model, language setting, chunk and overlap values are recorded for every run.
2. Original audio is untouched; all attempts and hashes are kept.
3. Timestamps from every chunk were offset back to the full timeline; every overlap join was checked.
4. Every difference against the reference is resolved with evidence (audible error, recognizer error, numeric normalization, pending) or listed as pending.
5. The report states what was listened to and what was only compared by tools.
6. No accuracy, error rate or percentage improvement is claimed without a human-checked reference.
7. Automated tests of the pipeline are labeled as testing the code, not the content.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Multi-engine local comparison with hashes, sequential runs and a loopback review page | Applied (pilot; results pending human review) |
| Eight-second per-channel windows with 1 s overlap for hard passages | Applied (pilot) |
| `-mc 0` for whisper.cpp to prevent repeated hallucinated lines | Upstream (reported bug) |
| Re-transcribing the final render to check words at cuts | Upstream |
| Any claimed word-error-rate improvement | Not verified: no human-checked reference exists in the sources |
| Cleaning or separation always improving recognition | Not verified: it can erase phonemes |

## Worked example

A 25-minute interview recorded on a phone and a lav (two channels in a stereo file).

1. `record` the file: hash, 25:03 duration.
2. Extract each channel to its own 16 kHz mono WAV; the lav channel is clean, the phone channel noisy.
3. `chunks --duration 1503 --chunk 600 --overlap 5` gives three chunks starting at 0, 595 and 1190 s.
4. Transcribe the lav channel with two engines (language set explicitly); add chunk offsets; merge by keeping the earlier chunk's words in each overlap.
5. `audit` the merged text against the engine pair's other output: 14 differences; listen to each; 9 were name spellings, 3 were real recognizer errors, 2 stay `[inaudible]` where two people spoke at once.
6. Save verbatim transcript, timestamps, the unresolved list and the run records separately from the caption text.
