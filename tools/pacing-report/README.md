# pacing-report

Measures the cadence of an exported short-form video so you can find the stretches where nothing changes and the places where the same punch-in zoom is used over and over. It reads the encoded file only (ffmpeg scene detection plus a small frame-difference pass), so it works on any edit, whatever tool made it.

Requirements: Python 3.10+, `numpy`, `Pillow`, and `ffmpeg` on PATH (or pass `--ffmpeg /path/to/ffmpeg`). No network, no API keys.

```sh
python tools/pacing-report/pacing_report.py final.mp4
python tools/pacing-report/pacing_report.py final.mp4 --max-static 3 --json report.json --csv shots.csv
python tools/pacing-report/pacing_report.py final.mp4 --beats templates/retention-beat-map.csv --strict
```

## What it reports

| Output | Meaning | Default flag |
| --- | --- | --- |
| Shot lengths | count, median, mean, shortest, longest, cuts per 10 s (ffmpeg `select='gt(scene,T)'`) | none (information) |
| STATIC stretch | time between two visual changes. A visual change is a cut, or a sampled frame that differs from the frame at the last change by more than `--change` (text pop, UI motion, camera move). A slow centre zoom (Ken Burns drift) does not count | longer than `--max-static` (3 s) |
| LONG shot | a shot longer than `--max-shot` (defaults to `--max-static`). It may still change inside; look at it | longer than 3 s |
| BUMP | a sudden centre zoom (1.05x to 1.35x within `--bump-window`, 0.25 s) with no cut | more than `--max-bumps` (2) in the video |
| Opening | time of the first visual change | later than 1.5 s |
| BEAT (with `--beats`) | planned cut time from the beat map versus the nearest detected cut, in ms | no cut within 250 ms |

Exit code is 0 unless you pass `--strict`, in which case any flag gives exit code 2.

## Limits (read before trusting it)

- It measures cadence, not quality. A clean report does not mean the edit is good; a flagged stretch can be a deliberate hold (a proof the viewer needs time to read, a pause before a reveal). Decide, do not obey.
- Soft transitions (dissolves, long blurs) can be missed by scene detection. Lower `--scene` (0.15 to 0.25) for edits that use them, and expect more false cuts on strobing or very textured footage.
- The bump detector only knows centre zoom-ins. It does not see off-centre pushes, shakes or zoom-outs.
- The `--change` threshold (mean absolute pixel difference, 0 to 255, default 6) is a starting point. Calibrate it on one video you know: raise it if captions that merely fade count as changes, lower it if a visible UI motion does not.
- Thresholds were checked on synthetic videos with known cuts, a 4.8 s static stretch and four bumps, and on a clean control with slow zoom drift. They were not calibrated on a library of real edits.
