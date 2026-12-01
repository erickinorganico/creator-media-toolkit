---
name: edu-episode-express
description: "Orchestrate a 2D vertical educational episode from approved script to verified MP4 with the fewest loops: order of stages, human gates, time targets (about 23 minutes from recorded voices to a verified render in the best measured run), the nine rules that prevented rework, a command flow, a timing log, and the short final report. Use when you have, or are about to have, voices for a short family-science cartoon and want the whole pipeline; use the stage skills (script, prepare, direct, produce, asset design) when you only need one stage."
---

# Fast 2D educational episode (orchestrator)

Goal: go from idea to a verified MP4 with the fewest turns. This skill decides **order and shortcuts**; detail lives in the stage skills. Reference measurement from a real series: **about 23 minutes from recorded voices to a verified MP4 with a single render** (episode 3); episode 2 took about 38 minutes because of one pipeline failure and one round of visual fixes.

## When to use / when not

- Use: a vertical (9:16, 1080x1920, 30 fps), 60-90 s episode with a recurring cast, a locked set, per-line voice takes, and an engine that renders a pure function of time.
- Do not use: one-off explainers, long videos, 3D/Blender or stop-motion productions (see the stickman and brickfilm skills).

## Stages, targets and human gates

| # | Stage | Skill | Target | Human gate |
| --- | --- | --- | --- | --- |
| 1 | Script | [character-led-science-script](../character-led-science-script/SKILL.md) + [edu-animation-script](../edu-animation-script/SKILL.md) | 10-15 min | **Script approval** |
| 2 | Voices (one take per line, approved voices) | [elevenlabs-voice](../elevenlabs-voice/SKILL.md) | n/a | Only when the owner asks; never regenerate existing takes |
| 3 | Prepare | [edu-episode-prepare](../edu-episode-prepare/SKILL.md) | 2-5 min (10-15 first time) | None |
| 4 | New pieces | [edu-asset-design](../edu-asset-design/SKILL.md) | 5-10 min | Only if a new piece changes the story |
| 5 | Direct | [edu-episode-direct](../edu-episode-direct/SKILL.md) | 10-20 min with the 1-minute audit loop (30-60 min the first time) | None |
| 6 | Produce and deliver | [edu-episode-produce](../edu-episode-produce/SKILL.md) | 12-15 min render + checks | **Human listening** and metadata cleaning before any publication |

## Inputs and tools

- An engine (or your own renderer) that reads: timeline from voices, a shot table, episode state functions, a cue sheet; renders `render(t)` deterministically; and has an **audit** (per-frame framing/coverage check, about 1 minute per pass) and a **stills sheet** (one frame per shot) so you never render video to review. The engine of the source series was not packaged; its contract is described in [edu-episode-prepare](../edu-episode-prepare/SKILL.md).
- Portable stand-ins in this repo: `tools/edu-episode/build_timeline.py`, `check_shots.py`, `place_cues.py`; `tools/cartoon-motion-stability/motion_report.py`.
- ffmpeg 6+, Python 3.10+. Pinned helpers: [ffmpeg-skill](../../vendor/ffmpeg-skill/SKILL.md) (`check.py --platform reels|tiktok|shorts`, `caption.py --karaoke`), [barty sound-effects](../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md), [earshot](../../vendor/earshot/skills/earshot/SKILL.md), [claude-animation-base](../../vendor/claude-animation-base/README.md) for a hand-painted starter character.

## Nine rules that prevent rework

1. **The hook is about the topic from second 0** and is understood with no context and no sound. Meta jokes go to the middle or end.
2. **Freeze the text before the voices.** If the script changes after recording, the caption follows what is heard. Never regenerate a take just to fix a line unless asked.
3. **Original designs only.** Do not draw protected characters or works, even redrawn or recolored, even if supplied. Offer an original piece that does the same job.
4. **Check whether another session or person is working** on the same episode folder: look at the modification time of `*events*.jsonl` and `STATUS-*.md` in the last version's `evidence/` and list it again after 10 s; if sizes grow someone is working, so ask (wait / parallel in a new version / stop them). Verify claims such as "I wrote X" in their log (count real Write/Edit calls, not reads).
5. **Do not render to review.** Use the audit loop plus stills, and render **once**.
6. **Launch the one-command produce script in the background** (`nohup ... &`) and wait with short sleep loops (under 10 minutes per wait).
7. **Deliver in batches** (50 files or fewer per transfer) into a new `production-vN` folder; the MP4 also goes to the chat/handoff.
8. **Keep a timing log** with UTC times per stage; it is evidence for the next run and for training material.
9. **Push lessons back** into the engine and the matching skill when you close (new hooks, pieces, recipes).

## Command flow (engine with the contract in edu-episode-prepare)

```bash
# 1) timeline from approved takes, then scaffold a new production folder
python tools/build_timeline.py dialogue.json --output timeline.json --srt captions.srt
python engine/tools/new_episode.py --origin origin/ --output production-v1
# 2) direct: write shots, episode state, episode.json, cues; loop on audit + stills
cd production-v1 && python audit.py && python stills.py evidence/contact-sheet.jpg
# 3) produce in the background
nohup python produce.py --name SERIES-EP###-TITLE-V1 --previous ../production-v0/final.mp4 > evidence/produce.log 2>&1 &
# 4) deliver (batches of <= 50 files)
python engine/tools/deliver_batches.py . /path/to/episode/production-v1/
```

Portable path without the engine: `build_timeline.py` -> write `shots.csv` -> `check_shots.py shots.csv timeline.json` -> render frames with your renderer -> `place_cues.py cues.csv --sfx-dir sfx --duration D --voice voice.wav` -> mux with ffmpeg ([edu-episode-produce](../edu-episode-produce/SKILL.md)).

## Timing log (copy this)

| Mark | UTC | What happened |
| --- | --- | --- |
| Start | | voices arrive; origin built; offset to the voice package (must be about 0) |
| Prepare | | folder generated; audit = 0 failures |
| Direct | | N shots, M crayon scenes, K effects; audit cycle: failures per pass |
| Produce | | frames N/N, 0 failures, decodes, LUFS, audio check |
| Self-critique | | sheets every 2.5 s; fixes; second render? |
| Total | | voices -> verified MP4 |

Measured cycles in the source runs: audit failures per pass 332 -> 60 -> 3 -> 0 (episode 2, 4 passes, about 4 min); 140 -> 0 -> 76 -> 2 -> 0 (episode 3, 5 passes, about 3 min). Render 2391 frames and 2575 frames took 9-10 minutes; the one-command script took about 15 minutes with 2 CPUs for 90 s of video.

## Review criteria

- Audit: 0 failures, no coverage gaps, whole duration covered; contact sheet readable without sound.
- Insertion acts never visible; strips checked at entrances, jumps and the ellipsis.
- Final MP4 decodes completely; audio check passes ([edu-episode-produce](../edu-episode-produce/SKILL.md)); self-critique sheets reviewed.
- The report says **verified by measurement; human listening pending**.

## Proven vs experimental

- **Proven in production:** the stage order, the audit-then-stills loop (about 1 minute per pass), one render per episode, the 23 and 38 minute runs, the failure that came from a hard-coded music end (fixed by making `music_end` a parameter).
- **Experimental:** the nine rules as a complete list; time targets for stages 1 and 4 are targets, not measurements.
- **Not verified:** portable stand-in tools in this repo were written to mirror the contract; they were not run against the original engine.

## Final report (short)

What was done; how it was verified (frames, failures, audio, LUFS); what is missing (human listening, metadata cleaning); total time; folder path.

## Worked example (invented)

Voices for "The Ramp Club" arrive at 14:02 UTC. `build_timeline.py` reports 19.8 s speech + 3.0 s sign-off, offset to the voice package 0.2 ms. Scaffold at 14:04. Direct 14:04-14:16: 14 shots, 2 crayon scenes, 31 cues; audit 118 -> 7 -> 0. Produce 14:17-14:28: 690 frames, audio check ok, -16 LUFS. Self-critique sheet shows an empty crayon scene bottom; fix and the final render is re-run once (total 31 min). Report: "verified by measurement, human listening pending".
