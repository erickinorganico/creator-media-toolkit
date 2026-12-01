# edit-review

Review helpers for an exported edit. Needs FFmpeg and ffprobe on PATH (or `--ffmpeg` / `--ffprobe`) and Pillow. Python 3.10+.

```sh
python3 edit_review.py sheet final.mp4 --tiles 4x3 -o sheet.png            # contact sheet with timecodes
python3 edit_review.py strip final.mp4 --cuts 12.4,31.0 --before 5 --after 5   # frames around each cut
python3 edit_review.py report final.mp4 --target-lufs -14 --max-true-peak -1.5  # LUFS, true peak, silences, black/frozen spans (JSON)
```

The report lists candidates, not verdicts: look at the frames and listen before calling anything a defect. Used by [professional-video-editing](../../skills/professional-video-editing/SKILL.md), [audio-workflow](../../skills/audio-workflow/SKILL.md) and [intent-driven-cuts](../../skills/intent-driven-cuts/SKILL.md).
