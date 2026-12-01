# Recovered production guides: validation

Validated on 2026-12-01 against base `2de762e`. The six routes cover 51 rewritten skills. The integration keeps the existing production excerpts and submodule revisions.

## Checks executed

- Python compilation: all 55 non-vendor Python files compiled.
- CLI smoke tests: 38 tool entry points returned zero for `--help`. Blender-only modules are checked inside Blender for scene work; `blender_job.py --help` also works in ordinary Python.
- `transcript_audit.py --self-test`: 6 checks passed.
- `invalidation_plan.py --self-test`: 5 checks passed.
- `python -m pytest -q` in `tools/stickman-rig`: 15 passed.
- `python -m unittest discover -s examples/production -p test_timeline.py`: 8 passed.
- Cartoon shot checker: PASS, 12 shots, mean 1.67 s, one punch shot, complete timeline coverage and cuts near dialogue.
- Relative links: 599 links checked across skill Markdown and references, zero missing targets, with pinned submodules checked out.
- The handoff privacy expression returned no matches in `skills`, `tools`, `templates`, or `examples`. The obsolete scripts and reference document were removed; the old seek script also contained a private source name and was removed.
- Synthetic `--voice-dir` smoke render passed. This verifies PCM duration measurement, stem mixing and the CLI, not real speech quality or forced alignment.
- Full video/audio decode and black-frame scans passed on all four exports. Source-frame seek checks are deterministic; the what-if closing clock matches its opening pixels.
- Brickfilm: real Blender 5.2.3 LTS, Cycles standard preset, 32 samples. The odd frame sequence is checked separately for missing, empty, unreadable, black or mixed-size images. Triangle BVH checks every two frames found no intersections between different groups, excluding the table and bokeh. Internal intersections within one figure are outside that checker.

## Delivered media

FFmpeg 9.0.2 `ebur128=peak=true` measures the encoded delivery, after AAC. Values below are measured results, not targets. All MP4s use H.264 and AAC.

| Example | Pixels | FPS | Frames | Duration | LUFS | True peak |
| --- | --- | --- | --- | --- | --- | --- |
| vertical-essay | 1080x1920 | 30 | 600 | 20 s | -14.0 | -2.3 dBTP |
| educational-cartoon | 1080x1920 | 30 | 600 | 20 s | -16.2 | -1.7 dBTP |
| what-if | 1080x1920 | 30 | 586 | 19.6 s | -14.0 | -2.3 dBTP |
| brickfilm | 1280x720 | 24 | 480 | 20 s | -16.5 | -1.9 dBTP |

## Interpretation and remaining review

Source samples and encoded contact sheets were inspected. They show the curb anchor, the rover flip/scuff/ramp, the cartoon reverse and drawn comparison, and the stick-figure clock/bell sequence. Caption placement and clipping were checked in these samples. The vertical pictures deliberately remain geometric stand-ins, enlarged and antialiased from a 480-wide design canvas.

Automatic freeze detection flags intentional reading/reaction holds and low-area animation in these schematic examples. It is a diagnostic, not a calibrated aesthetic pass/fail result. The final essay hold is deliberately longer than 2.5 seconds. Human playback, listening and acting review remain pending; no human listening is claimed. Earshot metering was also consulted; final loudness figures use the reproducible FFmpeg EBU R128 meter.

No voice recordings ship with these examples. Word positions are labelled estimates unless aligned words are supplied in the project. Measuring a WAV line does not align its words. Long takes are rejected when they overlap the next line or exceed the project; revise the shot table and beat starts explicitly.

The sound is synthesized placeholder atmosphere and action cues, not recorded foley. Replace the stems and do the voice-margin review for a spoken production. The default effects-only mix does not certify a future voiced mix.

The what-if short has a narration-derived duration rather than four equal five-second beats. The brickfilm delivers 24 fps on twos; the vertical examples deliver 30 fps. EEVEE, GPU render, final brickfilm quality, real recorded voices and ASR engines were not exercised in this integration.

No CI workflow was added. Local test results do not imply a remote CI run or editorial approval. The change is prepared for maintainer review; opening the PR and remote verification remain pending.

## Media fingerprints

| Example | MP4 SHA-256 |
| --- | --- |
| vertical-essay | `64d8490d450584803d3bdd54cef16f0cfec85aca4c3a754b5285af8fbb0ffede` |
| educational-cartoon | `cdc9138a5ee241a5ed15a0e2302e013ac6d018d1b569ff5ef47aef311cc34db4` |
| what-if | `4fca16e5713450623052cc2eddb6d4951b7769f37a63f04ac018b635f9b0cf15` |
| brickfilm | `03252e82351e2831e10ca06f5d9bcc4a636d794b91c45781458f0d268c22e983` |
