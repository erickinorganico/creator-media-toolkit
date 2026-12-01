# tools/edu-episode

Portable stand-ins for the steps of a 2D vertical educational-episode pipeline. Python 3.10+; `place_cues.py` and `audio_check.py` need numpy; `audio_check.py` also needs ffmpeg on PATH. No hard-coded paths. Every script has `--help`.

| Script | What it does | Used by |
| --- | --- | --- |
| `build_timeline.py` | Measures recorded takes (PCM WAV) or gives labelled estimates, lays lines out (chorus ids `07a`/`07b` start together; `start` pins a line; `total_duration` fixes length), writes `timeline.json` and word-chunk `captions.srt` | edu-animation-script, edu-episode-prepare |
| `check_shots.py` | Audits a `shots.csv` against the timeline: coverage, gaps/overlaps, long shots, same-scale runs, a cut near each line start. Table only, not pixels | edu-episode-direct |
| `place_cues.py` | Places effect WAVs from `cues.csv` on a stereo track, peak-aligned to the contact time, optionally ducked under a voice track | edu-episode-produce |
| `audio_check.py` | Audio receipt on the exported MP4: correlation, offset, voice margin over music+effects, LUFS, true peak | edu-episode-produce |

Quick test (synthetic data), from this folder:

```sh
python build_timeline.py ../../templates/edu-episode/dialogue.json --estimate --output /tmp/timeline.json --srt /tmp/captions.srt
python check_shots.py ../../templates/edu-episode/shots.csv /tmp/timeline.json   # expected: FAIL, the template table is a 3-row stub that does not cover the timeline
```
