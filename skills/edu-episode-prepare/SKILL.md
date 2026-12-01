---
name: edu-episode-prepare
description: "Start or resume a 2D vertical educational episode that already has approved voice takes: read only the documents that govern, check for another session working on the same folder, pick the last reproducible version, build the timeline from the takes, scaffold a new versioned production folder, and get the framing audit to zero failures. Describes the generic engine contract (timeline, shot table, episode state, cue sheet) and gives portable stand-ins. Use before directing; skip if the folder already audits clean."
---

# Episode stage 1 of 3: prepare

First stage after approved voices. Then [edu-episode-direct](../edu-episode-direct/SKILL.md) and [edu-episode-produce](../edu-episode-produce/SKILL.md). Orchestrator: [edu-episode-express](../edu-episode-express/SKILL.md).

**Goal (10-15 min the first time, 2-5 min once the routine is known):** a **new** `production-vN` folder that already renders and passes the audit, without touching earlier versions.

## When to use / when not

Use at the start or when resuming an episode that has busts/poses and approved takes. Do not use before the script is approved and the voices exist; write the script first ([edu-animation-script](../edu-animation-script/SKILL.md)).

## The engine contract (generic)

The source series ran on a private 2D engine that was not packaged. If you build or adopt one, these are the pieces the three stage skills assume:

| Piece | Role |
| --- | --- |
| `channel.json` | Cast, pose atlases per character (cells), forbidden cells/assets, framing parameters (see direct), fonts, palette |
| `engine/` | Core `render(t)` that is a **pure function of time** (same t = same image, seek-safe), caption renderer, mixer, auditor, stills tool |
| `timeline.json` | Per line: id, take path, start, end, duration, mouth envelope; produced from `dialogue.json` and the WAV takes (see `tools/edu-episode/build_timeline.py` for a portable stand-in) |
| `shots.js` (shot table) | One entry per shot: start/end, kind (single, reverse, table, detail, crayon scene), camera keys, actors with pose and per-shot nudges |
| `episode.js` | Functions of time that describe the set: light on/off, a click time, object positions, prop hooks, extra captions without audio |
| `episode.json` | Music start/end, silent spans (the ellipsis), music gain per span, `resolve_at` (the success moment), crayon spans |
| `cues.py` | The sound cue sheet: `(effect, t, gain, pan)` |
| `captions.js` | Phrase and word timings derived from the timeline |
| `assets/`, `audio/` | Pose PNG atlases; takes, `sfx/`, mix output |
| `evidence/` | Audit report, stills, QA receipt, logs |
| `examples/` | A full reference episode (the source series used a 42-shot episode as the pattern to copy) |

A portable minimum without an engine: `timeline.json` (build_timeline.py), `shots.csv`, `cues.csv`, your renderer, and the checks in the stage skills.

## Inputs and tools

- Approved takes (WAV), `dialogue.json`, approved script, the series' standing documents.
- ffmpeg/ffprobe, Python 3.10+, the stand-in tools in `tools/edu-episode/`.
- No audio is synthesized here. If a take is missing, **stop and tell the owner which one**; never generate it unless asked ([elevenlabs-voice](../elevenlabs-voice/SKILL.md)).

## Procedure

1. **Access (one call).** List the series folder. If you only see names, request access to the complete series folder once. Do not claim to have seen or heard anything you have not opened.
2. **Read only what governs, in one batch:** the agent/rules file; the **newest block only** of the continuity file; format-and-set, voices and personality notes; the newest script, the newest adjustments/status file, and feedback screenshots. Write one line per human decision in force: opening, confirmed gags, bans, sign-off text.
3. **Is someone else working?** List `evidence/` of the newest version and note the modification time of event logs and status files; list again after 10 s.
   - Size growing = an active session: ask the owner (wait / parallel in a new version / stop it). Do not touch its folder.
   - If a session says it "wrote" something, verify in its log by counting real write/edit calls, not reads.
4. **Choose the starting point.** The newest folder with a **complete MP4 and editables** is the last reproducible version (a folder with no MP4 does not count). If it already uses the engine (has shot table and episode files) start from it; otherwise start from a scaffold and reuse only its decisions (script, timings, takes).
5. **Stage the files** in one batch (50 or fewer per batch): the whole engine; from the origin: `timeline.json`, `assets.json`, pose PNGs and every take the timeline references.
6. **New episode without a timeline:**
   1. Write `dialogue.json` with the current script lines and the take path of each.
   2. `python tools/edu-episode/build_timeline.py dialogue.json --output timeline.json --srt captions.srt` (measures durations; does not synthesize).
   3. The offset between the built timeline and the voice package should be sub-millisecond (the source runs showed 0.2 ms and 0.17 ms).
7. **Generate the folder:**
   ```bash
   python engine/tools/new_episode.py --origin <origin> --output production-vN
   cd production-vN && python audit.py && python stills.py evidence/base-sheet.jpg
   ```
   - To continue the previous episode's set, copy that episode's example files over the scaffold.
   - `audit` must say `failures: 0`. Open the contact sheet yourself.
   - If characters or atlases changed, update `channel.json` and re-run the framing calculator first.
8. **Hand over** to direction with the list of decisions from step 2. Do not report every step to the owner; report only a block (access, active session, missing take).

## Montage / rhythm and sound design

Not decided here. Preparation only guarantees that line starts/ends and phrase timings exist so direction can cut on them ([edu-episode-direct](../edu-episode-direct/SKILL.md)) and the cue sheet can sit on the same clock ([edu-episode-produce](../edu-episode-produce/SKILL.md)).

## Review criteria

| Check | Pass when |
| --- | --- |
| Timeline vs takes | max offset under 1 ms; every line has a measured duration (no ESTIMATED warnings) |
| New folder | `production-vN` did not exist and earlier versions are untouched |
| Audit | 0 failures, no coverage gaps |
| Sheet | one frame per shot opens and each character is complete in frame |
| Decisions | the list of human decisions in force exists |

## Proven vs experimental

- **Proven in production:** reading only the newest continuity block; stopping when another session is active (an unfinished session was found and left alone in one run); building the timeline from takes and measuring the offset; starting from the newest reproducible version; new folder per version.
- **Experimental:** the portable stand-ins in this repo; the generic contract names (the original file names are engine-specific).
- **Not verified:** the original engine against this contract beyond what the logs show.

## Worked example (invented)

Takes `01.wav`..`14.wav` arrive for "The Ramp Club". `build_timeline.py` -> 14 lines, speech ends 19.8 s, max offset 0.2 ms. Another session's `status-v2.md` is still growing, so you work in `production-v3` and tell the owner in one line. Scaffold, audit: 118 failures (the shot table is a stub), expected; directing fixes them.
