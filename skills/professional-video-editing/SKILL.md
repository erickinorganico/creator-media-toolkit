---
name: professional-video-editing
description: "Edit recorded footage (talking head, tutorial, interview, vlog, class, multicam, long-form) into a finished video: ingest and proxies, sync, transcript-driven dialogue edit, B-roll and cut design, picture lock, color, audio finish, captions, conform and export, with measured review gates. Use when you have camera or screen recordings to cut, not footage you will generate or animate. For high-energy retention shorts pick fast-paced-retention-editing; for choosing each cut pick intent-driven-cuts; for the mix pick audio-workflow; for transcripts pick auditable-local-transcription."
---

# Professional video editing (recorded footage)

Turn raw recordings into a delivered video with a reproducible chain: ingest, sync, transcript, dialogue edit, cover, lock, finish, deliver. Every step names what to run and what to measure. Long detail lives in `references/`; read the one for the step you are on.

## Use it when / do not use it when

| Situation | Use |
| --- | --- |
| Camera, phone, screen or webcam recordings to cut into a short, tutorial, interview, class, vlog or long-form video | This skill |
| You want a punchy, effect-heavy retention edit | [fast-paced-retention-editing](../fast-paced-retention-editing/SKILL.md) after the dialogue edit here |
| You are deciding what each cut or transition should do | [intent-driven-cuts](../intent-driven-cuts/SKILL.md) |
| Dialogue cleanup, music, ducking, SFX, loudness, stems | [audio-workflow](../audio-workflow/SKILL.md) |
| You need a word-timed transcript with an audit trail | [auditable-local-transcription](../auditable-local-transcription/SKILL.md) |
| Hook wording and the first three seconds | [video-hook](../video-hook/SKILL.md) |
| The picture is generated or animated in code (HyperFrames, Blender, canvas) | [audiovisual-production](../audiovisual-production/SKILL.md) and [code-animation-qa](../code-animation-qa/SKILL.md) |
| Final package and platform checks | [delivery QA](../../workflows/delivery-qa.md) |

## Evidence tags used below

- **Proven**: shipped, approved or measured on a real run in the project sources.
- **Applied**: used on real pieces in the project logs, but approval is not recorded.
- **Upstream**: documented with its own measurements by a pinned third-party tool; not re-verified here.
- **Experimental / Not verified**: pilot, proposal, rejected or untested.

## Inputs and tools

Inputs: the raw files untouched, a brief (audience, runtime, destination platform, language, approver), brand assets if any, and any script or outline.

| Job | Tool |
| --- | --- |
| Probe, VFR detection, HDR or Log flags | [ffmpeg-skill `probe.py`](../../vendor/ffmpeg-skill/scripts/probe.py) |
| Proxies for editing or for model review | [`proxy.py`](../../vendor/ffmpeg-skill/scripts/proxy.py) (default 640 px, CRF 30; not for delivery) |
| Audio sync, drift, multicam | [`sync.py`](../../vendor/ffmpeg-skill/scripts/sync.py), [`multicam.py`](../../vendor/ffmpeg-skill/scripts/multicam.py) |
| Silence and filler removal, word-timed cuts | [`silence.py`](../../vendor/ffmpeg-skill/scripts/silence.py), [`cut.py`](../../vendor/ffmpeg-skill/scripts/cut.py), [`scenes.py --find`](../../vendor/ffmpeg-skill/scripts/scenes.py) |
| Transcript-driven pipeline with review gate | [cut-silences](../../vendor/hyperframes-student-kit/.agents/skills/cut-silences/SKILL.md), [cut-mistakes](../../vendor/hyperframes-student-kit/.agents/skills/cut-mistakes/SKILL.md), [edit-video](../../vendor/hyperframes-student-kit/.agents/skills/edit-video/SKILL.md), [short-form-edit](../../vendor/hyperframes-student-kit/.agents/skills/short-form-edit/SKILL.md) |
| NLE-side editorial rules (DaVinci Resolve) | [rough-cut](../../vendor/video-editor-skills/skills/rough-cut/SKILL.md), [vlog-pacing](../../vendor/video-editor-skills/skills/vlog-pacing/SKILL.md), [broll](../../vendor/video-editor-skills/skills/broll/SKILL.md), [captions](../../vendor/video-editor-skills/skills/captions/SKILL.md), [voice-and-audio](../../vendor/video-editor-skills/skills/voice-and-audio/SKILL.md), [music-and-sound](../../vendor/video-editor-skills/skills/music-and-sound/SKILL.md), [youtube-export](../../vendor/video-editor-skills/skills/youtube-export/SKILL.md) |
| Color, B-roll cutaways, joins, J/L, export presets | `color.py`, `broll.py`, `join.py`, `export.py` in `../../vendor/ffmpeg-skill/scripts/` |
| Motion B-roll timed to words | [motion-broll](../../vendor/barty-motion-graphics/skills/motion-broll/SKILL.md) |
| Listening, scoring and SFX when you cannot hear | [earshot](../../vendor/earshot/skills/earshot/SKILL.md) |
| Contact sheet, cut strips, loudness and black/freeze report | [`tools/edit-review/edit_review.py`](../../tools/edit-review/edit_review.py) |
| Decision log | [`templates/edit-decision-log.csv`](../../templates/edit-decision-log.csv) |
| Which layers to redo after a change | [`tools/invalidation-plan/invalidation_plan.py`](../../tools/invalidation-plan/invalidation_plan.py) |

Open tools: FFmpeg 6.1+ and ffprobe, Python 3.10+, a local speech recognizer. An NLE (DaVinci Resolve, Premiere, Final Cut) works as well; the numbers below are tool independent.

## Procedure

### 0. Brief and project layout

1. Write down destination, runtime, aspect ratio, language, approver, deadline and "must keep" moments. Pick the delivery spec now (see [conform and export](references/conform-and-export.md)); it decides frame rate, loudness and safe zones for every later step.
2. Create folders: `source/` (read-only originals), `proxy/`, `audio/`, `graphics/`, `music/`, `selects/`, `work/` (versioned sequences), `export/`, `review/`. Never edit or rename originals. Keep a per-version note of what changed.
3. Start the [decision log](../../templates/edit-decision-log.csv). One row per kept range, cut, insert and flag, with the reason. It is what you will use for revisions ("cut 02:14 to 02:20") and for the handoff.

### 1. Ingest and organize

Probe every file and record frame rate, variable-frame-rate flag, color transfer, pixel format, rotation, audio channels and sample rate. Phone and screen recordings are variable frame rate until proven otherwise; conform them once before editing. HDR and Log sources need a decision before color work. Hash the originals. Make proxies only when playback is slow, and keep a stable source ID in the proxy name so relinking is exact. Details, device notes and commands: [ingest and sync](references/ingest-and-sync.md). **Upstream.**

### 2. Sync

- Camera plus external recorder: `python3 vendor/ffmpeg-skill/scripts/sync.py camera.mp4 recorder.wav --replace-audio -o synced.mp4`. Add `--fix-drift` for takes longer than about 10 minutes from separate devices.
- Several cameras: `multicam.py cam_a.mp4 cam_b.mp4 --offsets-only`, then `--switch "0-12:0,12-30:1"` for the cut list.
- A `confidence` under 0.3 is suspect: look for a clap or enlarge `--analyze-seconds`. These tools align audio only; they never prove lip sync. Spot-check the start, the middle and the last minute of every long take by eye. **Upstream.**

### 3. Transcribe and log

Make a word-timed transcript with a local recognizer (see [auditable-local-transcription](../auditable-local-transcription/SKILL.md)). Read it as a story. Log usable takes by timecode: claims, strongest reactions, visible results, defects, retakes. Mark spoken notes to the editor ("roll the demo here") as markers, not content.

### 4. Dialogue edit (audio first)

Edit from the transcript and word times, never from volume alone: a volume-only silence cut on a 34-minute class gave about 800 choppy pieces, while the word-timed cut gave about 120 that the creator accepted. **Upstream.** Order of passes:

1. **Assembly**: drop whole takes you will not use, put kept ranges in recorded order unless the brief asks otherwise.
2. **Retakes and false starts**: keep the last complete clean take; cut the restart cue with it ("let me do that again"). Join two takes only where both sides are silent. Unsure whether a repeat is emphasis or a flub: keep it and flag it.
3. **Silence and pauses**: use the table in [dialogue edit](references/dialogue-edit.md). Starting values: shorten only pauses over 0.55 s; keep 0.14 to 0.24 s of breath; keep 0.22 s before the first word and 0.34 s after the last. **Upstream.**
4. **Fillers**: in a natural vlog or class, keep them unless they are dead air on their own. In a tight short, cut a filler only when there is silence on both sides; otherwise it clips the neighboring words.
5. **Listen without pictures** for clipped consonants, missing room tone and audible joins. Add a 20 to 30 ms fade at hard joins if one clicks.

Produce a re-timed transcript from the final cut: captions, anchored graphics and SFX all derive from it.

### 5. Cover and shape

- Give every cut a reason ([intent-driven-cuts](../intent-driven-cuts/SKILL.md)): inserts as proof, reactions for consequence, B-roll to bridge place or time, J/L cuts for continuity.
- Look at B-roll before placing it: a contact sheet at 2 frames per second, then read what is said right before and after. Cutaway length follows the action: 2 to 4 s for a quick cutaway, 6 to 8 s for a transition sequence, 10 to 15 s over an outro. **Upstream.**
- Check eyelines, screen direction and action continuity across each edit; keep room tone under cutaways.
- Layouts, punch-ins and split-screen numbers by format: [cover and assembly](references/cover-and-assembly.md).

### 6. Picture lock

Lock after the rough animatic or rough cut has been watched at speed, before polished graphics. After lock, any timing change rebuilds the dependent captions, graphics and sound from the same time map; use `invalidation_plan.py` to list what to redo. Export a review copy with burned timecode and keep the sequence versioned.

### 7. Graphics and captions

Add after lock. Keep text inside the safe area for the platform (for 1080x1920: x 90 to 930, y 200 to 1600 as a starting rule). Captions show the meaning of the speech, written correctly (no stutters or fillers, names checked), unless the brief asks for verbatim. Do not cover the speaker's mouth, least of all in the first second. Burn captions after any crop or resize, never before. Title cards: see [cover and assembly](references/cover-and-assembly.md) for the "title only in the hook" rule.

### 8. Color

Fix exposure and white balance first, match cameras, then apply a creative look if the brief wants one. Convert HDR to SDR before an SDR delivery; apply the right LUT to Log footage before anything else. Full procedure and checks: [color](references/color.md).

### 9. Audio finish

Clean dialogue, then add ambience, music and effects on separate tracks and measure the exported file against the destination. Work in [audio-workflow](../audio-workflow/SKILL.md). Starting points: music bed about 11 dB under the voice (working range 9 to 14 dB) and ducked under speech; social delivery near -14 LUFS integrated with true peak at or below -1.5 dBTP; never fade the last spoken word. **Upstream.**

### 10. Conform and export

Relink to full-resolution sources, check for offline media and accidental proxy exports, export the master, then the platform versions. Commands: [conform and export](references/conform-and-export.md).

### 11. Review gates and handoff

Run the pass/fail list below and the longer gates in [review and acceptance](references/review-and-acceptance.md). Package: master, cover, caption file (SRT), credits, editable timeline or interchange file when requested, decision log, review record. Say what was implemented, what was verified and what a human approved; they are different statements.

## Rhythm starting points by format

| Format | Numbers to start from | Tag |
| --- | --- | --- |
| Short talking-head reel | Speech starts within 0.1 s; pauses between phrases under about 0.2 s; natural beats 0.2 to 0.4 s stay; average shot 1.1 to 1.4 s, none over about 2.8 s; first cut at 0.6 to 1.0 s on the first charged word; speaker on screen about 45% of the time and never gone more than about 3.5 s | Upstream |
| Tutorial or class | Pause rule 0.5 s trigger, 0.3 s kept | Upstream |
| Vlog or conversational | Pause rule 1.0 s trigger, 0.6 s kept; 0.5 s of room before the first word of a scene and 0.6 s after the last; 0.5/0.3 felt "popping" | Upstream |
| Long-form explainer (about 10 minutes) | Median scene about 6 s, 98 to 115 scenes, 36 to 43% real moving footage in one production batch | Applied |

These are starting points for your own style, not rules. Measure your own pauses and shot lengths on the cut you like best and match them.

## Sound design

Effects follow visible actions, not every cut: a soft air whoosh on a real spatial move, a damped tap when a logo lands, a dry click for small UI, paper for documents, one short warm tone for a check. Avoid zaps and pitch-drop plops. Vary the files for repeated items so a list does not sound like a loop. In reflective vlogs literal foley (a zipper for a bag) read as cheesy; one soft untuned riser that peaks on the cut and the footage's own natural sound worked better. Align the sound's peak, not its file start, with the frame: `earshot make` reports "peak at" for each file. **Upstream.** More in [audio-workflow](../audio-workflow/SKILL.md).

## Review criteria (pass/fail)

Run on the exported file, not the timeline.

1. **Opening**: first frame meaningful; first spoken word survives any impact sound; nothing covers the mouth in the first 2.5 s (frame by frame).
2. **Every cut**: a 10-frame strip each side (`edit_review.py strip`) shows no one-frame empty panel, flash, duplicated frame or caption flashing over the wrong shot.
3. **Words whole**: re-transcribe the exported file and compare the words at every cut with the raw take. A transcript match is not proof; listen to each join.
4. **Sync**: the first and last minute of each long take look in sync at 1x; re-run `sync.py` on the output and expect an offset near 0.
5. **Loudness**: integrated and true peak measured on the delivered stereo file (`edit_review.py report --target-lufs -14 --max-true-peak -1.5`). A mono file reads about 3 dB lower.
6. **Black and freeze**: every black or frozen span reported is accounted for (intentional or fixed).
7. **Text**: names, numbers and on-screen text correct; captions readable on the actual background (measure contrast on the pixels behind them) and clear of platform UI.
8. **Format**: resolution, frame rate, aspect, pixel format, color tags and faststart match the destination (`check.py --platform ...`).
9. **Phone view**: scan the full piece muted at phone size and once with sound at 1x.

## Proven vs experimental

| Technique | Status |
| --- | --- |
| Word-timed (transcript-driven) cutting instead of volume-only silence removal | Upstream |
| Review-gated mistake removal (propose with context, human approves, then render) | Upstream |
| Selecting exact frame numbers in one pass instead of encoding segments separately and concatenating (separate encodes drifted lip sync by about one frame at half the joins) | Upstream |
| Measuring loudness on the stereo delivery (a mono file read 3 dB low and one reel shipped too loud) | Upstream |
| Hook plus host take assembled with identical segment parameters then concat-copied; draft marking until rights and approval are confirmed | Applied |
| Split-screen layout (host on top, material below) with 1 to 3 word captions on the seam | Applied, approval pending |
| Title shown only during the hook, behind the subject with a person matte | Applied, approval pending |
| Re-fitting a silent long-form edit to a later voice track with a monotone anchor chain (the first greedy method left segments 2 to 7 s off) | Applied |
| Using an AI video model to "watch" a render | Experimental: it hallucinates effects; verify every claim on real frames |
| Any claim that an edit will perform or go viral | Not verified |

## Worked example

Brief: a 7-minute tutorial recorded on a phone plus a screen capture, delivered as a 16:9 video and a 45-second vertical teaser.

1. Probe: the phone clip is variable frame rate; conform it to 30 fps (`fit.py --fps 30`), keep the screen capture as is, hash the originals.
2. Sync the lav recording to the phone clip with `sync.py ... --replace-audio`; confidence 0.8, offset 0.42 s; re-run on the output to confirm about 0.
3. Transcribe locally, read it, log three retakes and one spoken note.
4. Word-timed cut with 0.5 s trigger and 0.3 s kept pauses; listen without picture; fix two clipped consonants by widening the tail pad to 0.12 s.
5. Cover: screen-capture inserts on every UI mention (0.6 to 1.5 s for detail shots), two J-cuts into demos, music bed 11 dB under voice, ducked.
6. Lock, add lower thirds and captions, grade the phone clip to match the screen capture white point.
7. Export master (H.264, AAC 192 kbps, faststart, -14 LUFS, -1.5 dBTP), cut the teaser from the same timeline in its own 9:16 composition (do not crop the 16:9 blindly), run the review list, package with SRT and credits.

## Related

[Delivery QA](../../workflows/delivery-qa.md), [review and iterate](../../workflows/review-and-iterate.md), [production and editing](../../workflows/production-and-editing.md).
