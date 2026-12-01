---
name: auditable-local-transcription
description: "Transcribe recordings locally with word or segment timestamps and an audit trail. Use for dialogue logging, caption preparation, and verification of low-confidence passages."
---

# Auditable local transcription

1. Extract a clean mono WAV with FFmpeg and record the source filename and duration.
2. Run a local speech recognizer with timestamps and compare low-confidence passages against the waveform and original recording.
3. Save a verbatim transcript, timestamps, and unresolved passages separately from any edited captions.

### Local preparation

```sh
ffmpeg -i recording.mp4 -vn -ac 1 -ar 16000 speech.wav
```

Keep the source untouched. When processing in chunks, retain start offsets, use a short overlap, and check joins for duplicated or omitted words. Record the model and effective language setting alongside the output.
