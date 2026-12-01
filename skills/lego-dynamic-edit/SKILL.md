---
name: lego-dynamic-edit
description: "Conform rendered brick-animation footage into a fast multicamera cut: shot inventory and catalogue, edit decision list (EDL) with frame-accurate source offsets, 1.2-2.8 s shots, lip-sync windows, gag cuts, news-desk inserts, shot-by-shot image-to-narration review, patched re-cuts, procedural sound effects and final QA. Use after the shots are rendered and before the graphics layer. Includes a runnable EDL validator and a worked example."
---

# Dynamic edit for brick animation

A cut of miniature animation is boring when the shots are long, abstract or repeated. This skill turns a library of rendered shots plus a voice track into a cut that keeps moving, and gives a procedure to check it before anyone watches it.

## When to use / when not

- Use when you have rendered shots (several cameras per shot, a catalogue of reusable clips, a voice track) and need the first or the next version of the cut.
- Use it again when a reviewer says "it is boring", "the picture does not match what is said" or "something looks wrong at 01:12".
- Not for the graphics layer (kickers, subtitles, brick-wall transitions): see [lego-cinematic-finishing](../lego-cinematic-finishing/SKILL.md). Not for filming the shots: see [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md). Gags: [lego-brickfilm-humor](../lego-brickfilm-humor/SKILL.md). Render queue: [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md). Clip library: [lego-asset-library](../lego-asset-library/SKILL.md).

## Inputs and tools

- Rendered frame folders (one per shot and camera), a voice file with word timings, and a catalogue of reusable clips.
- [edl_check.py](../../tools/brickfilm-kit/edl_check.py): validates an EDL (ordering, gaps, handles, shot length statistics). `--help` documents the JSON.
- [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py) for strips and QA sheets, [check_frames.py](../../tools/brickfilm-kit/check_frames.py) for missing frames, [post_twos.py](../../tools/brickfilm-kit/post_twos.py) for the clean base encode, [frames_to_cues.py](../../tools/brickfilm-kit/frames_to_cues.py) and [mix_cues.py](../../tools/brickfilm-kit/mix_cues.py) for sound.
- ffmpeg and Python 3.10+ with Pillow and numpy. A scratch folder per version.

## Golden rules (each one is a rejected cut)

1. **Pace:** 1.2-2.8 s per shot following the voice. Only lips to camera or a gag payoff may run 3-4 s. A shot over 4 s without lips or a payoff is boring; the validator warns about it.
2. **Every narration line has an image.** Illustrate it literally or with a visual joke. Abstract shots (empty set, table from above, loose blocks) that need a caption to be understood are out.
3. **The presenter character is in frame most of the time** (more than half of the running time in the approved cut), always in the same outfit. No half-built body, no wrong costume.
4. **Use the material that exists.** Unused gags from earlier shoots and library clips are a cost already paid; a reviewer who finds them unused is right to complain.
5. **News-desk device:** the presenter has lips on the explanatory lines (definitions, the law, "this is what the topic is about") and the screen behind is filled with a related clip.
6. **Cut clean, add text afterwards.** The picture version has no captions or graphics; they live on separate tracks added by the finishing step.
7. **If the voice must be faster, cut at the original speed and speed both together at the end** (`setpts=PTS/1.15` and `atempo=1.15`). Lips stay in sync, and the voice is never regenerated.

## Procedure

### 1. Inventory
Scan every frame folder and write `inventory.json`: id, folder, first frame, last frame, step (2 for animation on twos), fps. Make strips of four frames per clip for a quick look. Note: one-to-three-frame stills are only good as a hit of 1.5 s or less; the validator rejects a longer segment on them.

### 2. Catalogue
Join the inventory with its descriptions: what happens, what concept it illustrates, which characters appear, lip-sync window if any. Keep the "probable use" and a note per clip. A clip nobody can find does not exist.

### 3. QA the previous cut
Pull two frames per shot (at 20 % and 80 %) with a label `index id camera time`, put 40 per sheet, and review with a fast reviewer. Output: `per_shot` score, `veto` (never reuse), `fix_in_3d` (repair before re-rendering), `best_shots`. Typical defects: seams between pieces, a hollow phone, a floating head, wrong clothes, a back of the head to camera.

### 4. Fix in 3D only what the edit needs
Look-dev one or two frames of every repaired shot at low resolution before queueing it (see [lego-cinematic-look](../lego-cinematic-look/SKILL.md)). A corrected scene gets a new suffix; never overwrite a file a render job may already have taken.

### 5. Write the EDL
One director pass (human or model) with the brief: word timings per paragraph, the catalogue, contact sheets, vetoes, new shots and the rules above. Ask for the script that validates its own work, and for a note per act. The EDL format:

```json
{"duration": 14.0, "fps": 24,
 "segments": [{"t0": 0.0, "t1": 1.8, "clip": "courier_main", "from": 0.0, "note": "setup"},
              {"t0": 1.8, "t1": 3.2, "clip": "courier_close", "from": 1.8, "lips": true}],
 "blacks": [[7.9, 8.0]]}
```

Conventions that matter:

- **Source frame from source time:** `frame = first + round(from * fps)`, rounded to a rendered (odd) frame when the clip is on twos. Frame 1 is time 0.
- **Synced shots:** a shot made for the voice has frame 1 at `voice_in - lead` (a half-second lead worked). Lip segments only live inside that window: `from = t0 - (voice_in - lead)`.
- **All cameras of one shot share the animation**, so cutting main to close to side at the same `from` never jumps. That is the multicamera trick; use it for every cut inside one action.
- **Cut on motion:** a step, a hand arriving, a plate sliding. A cut on a held pose reads as a mistake; a cut on motion is invisible. Keep the action axis (do not swap the side the character walks toward) unless you show the turn.
- **Rhythm map:** a quick pair (1.2 s, 1.2 s), one longer shot (2.5 s), then the hold for the gag payoff (3 s). Return a motif (the same insert) two or three times in a video so it reads as language. Black frames of 0.1-0.25 s between acts, drawn inside existing segments so the voice never shifts.

Run the validator before anything else:

```
python edl_check.py edl.json --inventory inventory.json --min-shot 0.8 --max-shot 4
```
It reports counts, median and mean shot length, and errors for overlaps, gaps, a range outside rendered frames, lip segments outside their window. Exit code 1 means fix before rendering.

### 6. Render only what the EDL uses
Compute the frame range of every shot and camera from the EDL (plus two frames of handle) and queue only those, on odd frames. This saved about 40 % of render time in the production this was learned on. Check the result with `check_frames.py --first N --last M --step 2`.

### 7. Assemble
Build the base cut with ffmpeg: one source per segment, frames chosen by number (take the nearest rendered frame with `bisect`, never by list index, because only ranges were rendered), concat, then `post_twos.py` for grade and letterbox. Proven patterns:

- Source order for a shot: the newest render folder first; if the shot was redone but lacks that camera, use its newest main camera, never the old coverage.
- Scope crop: `scale=1920:-2,crop=1920:804:0:(ih-804)*yc,pad=1920:1080:0:138`; `yc=0.3` in close-ups where the head fills the frame.
- Chroma screen behind the presenter: `colorkey=0x63c18f:0.12:0.04` on the exact green after the colour transform. `chromakey` in YUV eats blue sets.
- Light finish only: `eq=contrast=1.04:saturation=1.07,vignette=PI/7,noise=alls=2`. No bloom or strong grain over faces.
- Version names `name-vN-vK`, never overwritten; a status file with duration, shot count, speed and "pending human review".
- Synthetic test before queueing the real assembly: fake folders from `testsrc2`, five segments covering a shoot clip, a library clip, a still, a chroma insert and a zoom. Duration must equal the sum of segments divided by the speed factor.

### 8. Image-to-voice review, shot by shot
For each shot take the middle frame, put 16 per sheet with the exact words said, and score 1-3 (3 illustrates the idea, 2 only accompanies, 1 confuses or contradicts). Output a short report (ten worst comprehension problems), a list of replacements from the catalogue that keep t0/t1, and a list of 25-45 spots where no clip explains the idea and a graphic is needed. In the production measured, of 182 shots 61 illustrated, 97 only accompanied and 24 confused. Typical failures: the protagonist playing the opposite character, an image that says the contrary of the line, an exchange cut just before the receiver gets the item, extras who are not story characters illustrating a number. Keep the gags that the client asked for even when the reviewer wants them out, and ask before lifting a veto.

### 9. Patched re-cut
Apply the replacement list to a new EDL and reuse every segment of the previous version whose dictionary (without `note`) did not change. Twelve shots were redone in about six minutes. Leave the base with voice only; the mix is built later from the final timeline.

## Sound for the cut

- Procedural effects (numpy at 48 kHz mono) avoid library licences: night street ambience (pink noise 120-1800 Hz at -44 dB), arena crowd with swells (250-4200 Hz at -27 dB), canvas thump (58 Hz decaying plus noise), three claps, a camera flash burst every 0.75 s, a falling whistle for a drop, a glitch zap.
- Events come from the EDL `sfx` list or from the animation cues ([frames_to_cues.py](../../tools/brickfilm-kit/frames_to_cues.py)). Mix them with [mix_cues.py](../../tools/brickfilm-kit/mix_cues.py).
- **Lesson:** effects at -16/-21 dB RMS, plus a whoosh for each text, covered the narration ("too loud and meaningless"). Rules: no effect without something visible landing on that frame; peak levels before mastering are plate click -9 to -11 dBFS, soft thud -14 to -20, whoosh -19 to -22, tick -22 to -24; ambience only on the shots where the place is visible.
- With a voice present all other sound stays at least 9 dB below it. Measure with [duck_guard.py](../../tools/brickfilm-kit/duck_guard.py) (20 ms windows; median of the rest minus the voice should be about -14 dB).
- Master in two passes to -14 LUFS with a true peak of -2 dBTP or lower (-1.5 was used on long pieces). Details in [references/sound-and-mastering.md](references/sound-and-mastering.md).

## Review criteria (a cut is ready when)

- `edl_check.py` exits 0; median shot 1.2-2.0 s; no shot over 4 s without lips or a payoff.
- A contact sheet with one frame per shot (10 columns) shows no nape-of-neck, no seam, no hollow prop, no wrong costume, no empty frame, no black frame caused by a missing source frame.
- The review of step 8 has no score-1 shot left, or each has a written reason.
- ffprobe duration equals the voice length divided by the speed factor; loudness -14 LUFS; effects pass the 9 dB guard.
- You looked at the master sheet yourself. Never say "it is done" from a log.

## Proven vs experimental

- **Proven in production:** the EDL conventions, the multicamera same-`from` cut, rendering only used frames, patched re-cuts, the 9 dB guard, the speed-up with picture and voice together, the scope crop and chroma recipe.
- **Experimental or only partly measured:** the pace numbers come from one reference trailer (103 shots in 158 s, median 1.1 s, 2.40:1 frame) and from one rejected-and-then-approved series; they are a starting point, not a law. The shot-by-shot scoring depends on the reviewer. The tool here validates structure, not taste.

## Worked example

[references/example-edl.json](references/example-edl.json) with [references/example-inventory.json](references/example-inventory.json) is a cut of the [brickfilm example](../../examples/production/brickfilm/) (a courier, a gap, a sliding plate; 19.9 s, 13 shots). It assumes that the three coverage cameras (main, close, bridge insert) were each rendered over the whole 480 frames, which the example scene script does not do by default (it renders one camera per beat); treat the file as a template for a real coverage shoot.

```
python tools/brickfilm-kit/edl_check.py skills/lego-dynamic-edit/references/example-edl.json \
    --inventory skills/lego-dynamic-edit/references/example-inventory.json --min-shot 0.8 --max-shot 4
{"segments": 13, "median_s": 1.6, "mean_s": 1.53, "shortest_s": 1.1, "longest_s": 2.0, "errors": 0, "warnings": 0}
```

How it is built: the walk is covered by two cameras at the same `from` (the cut lands mid-step); the head turn (8.3 s) comes before the plate slides (9.4 s), so the viewer hears the cause before seeing it; the seat at 13.0 s is held for a full second on the bridge insert as the payoff; the crossing alternates close and main on the same axis; the video ends on the landing hop. If you point a segment at frames that were never rendered, the validator prints `source range ... is outside rendered frames`, which is the failure it exists to catch (it did, when the first draft used a 5-frame still for 1.3 s).

More: [references/pace-and-reference.md](references/pace-and-reference.md), [references/sound-and-mastering.md](references/sound-and-mastering.md).
