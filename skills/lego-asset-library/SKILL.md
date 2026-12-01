---
name: lego-asset-library
description: "Plan, render, catalogue and reuse a library of brick-animation clips and assets: what makes a clip reusable (one action, quiet buffers, no text or faces), a manifest per clip with rights, scale, pose, events and dependencies, a batch production procedure, timings, a catalogue and validation tool, and a relocation check. Use when building footage for future videos or when indexing models, rigs and sets so they can be found and moved."
---

# Reusable brickfilm asset library

A library is worth the render time only if a clip can be found, trusted and dropped into a cut without opening the scene that made it. This skill covers two layers: rendered clips, and the models, rigs and sets behind them.

## When to use / when not

- Use when producing "stock" shots for later videos (money, banks, trade, news desks, concept demonstrations), when a project has many scenes and nobody knows what exists, or when a library must move to another machine.
- Not for the cut itself ([lego-dynamic-edit](../lego-dynamic-edit/SKILL.md)), nor for one-off hero shots. Cameras: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md). Hands and props: [lego-grip-contact](../lego-grip-contact/SKILL.md). Render queue: [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md).

## Inputs and tools

- Scene scripts (one function per clip), a farm or a GPU, a place for the library.
- [clip_catalog.py](../../tools/brickfilm-kit/clip_catalog.py): validates every clip folder against its manifest and writes `catalog.csv`, `catalog.md` and a contact sheet. [references/manifest-template.json](references/manifest-template.json) is the manifest.
- [check_frames.py](../../tools/brickfilm-kit/check_frames.py), [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py), [folder-render-farm](../../tools/folder-render-farm/README.md).

## What makes a clip reusable

1. No presenter character and no lips: only extras, or no figures. A clip with lip-sync only works with its own voice.
2. No text and no numbers in 3D. Amounts and labels go into the composition, where they can change.
3. **One clear action.** A quiet buffer of at least 12 frames at the start and at the end, for titles and for a cut that does not land on motion by accident.
4. Everything is ASSEMBLED or DISASSEMBLED piece by piece (stack, slide, hide-from-frame, including children) rather than appearing.
5. A camera with intent ([lego-cinematic-camera](../lego-cinematic-camera/SKILL.md)), never only a fixed frontal one.
6. Screens for inserted graphics: an emissive green surface IN FRONT of its frame by at least 0.8 mm. If it is coplanar it renders black on a GPU even though it looks fine on a CPU.
7. Money from real pieces: stacks of 1x2 plates (LDraw colour 73 blue, 378 sand green), coins as 1x1 round gold (297). Colour choice carries the currency; no printed values.
8. A note in the manifest saying what happens at which frame feeds the catalogue; the events list feeds the sound.

## The manifest and the catalogue

Every clip folder has `manifest.json` ([template](references/manifest-template.json)) and `frames/`. Rights are written down per clip: `own`, or the model's author and licence (CC BY and CCAL require credit). Scale and start pose are written so that two clips can be put side by side. All paths are relative to the clip folder.

```
python tools/brickfilm-kit/clip_catalog.py library/ --out catalog      # writes catalog.csv / .md / _sheet.jpg
python tools/brickfilm-kit/clip_catalog.py library/ --check            # exit 1 on problems
```
It reports: missing fields, id differing from the folder, text baked in 3D, lip-sync, absolute or parent-escaping paths, dependencies that do not exist, missing frames for the step, quiet buffers below 12 frames, events outside the clip. A clip that replaces another carries `supersedes`; mark the old one obsolete in the catalogue and never overwrite frames a job already took (render to a suffix folder: `_v2`).

## Production procedure (cloud to GPU)

1. **Write the clip function** in the library module and register it in the clip list.
2. **Build and overlap QA** with at most two Blender processes at a time: [intersection_qa.py](../../tools/brickfilm-kit/intersection_qa.py). Feet on the floor are normal contacts; every other pair gets fixed.
3. **Look-dev:** one mosaic of three frames per clip (start, key moment, end) at 480x270, 12 samples. Check framing, focus, nothing floating, and that the idea is understood without text.
4. **Batch:** copy the blends to the farm, write one verification job, then one render job per clip with all odd frames at 40 samples; filler priority (`w_`) so that urgent episode work goes first, `b_` for urgent library work.
5. **Upload and verify** (blends, manifests, audio, verifier in one transfer) and release the renders only after the verification receipt is all OK.
6. **Encode the previews** in the same batch: a silent preview for each clip and a 720p, or a delivery with audio where the clip has sound.
7. **QA:** contact sheet of the 720p previews at 10 %, 50 % and 95 %; frame count equals duration times 12 for clips on twos; run `clip_catalog.py --check`; update the catalogue and the project doc.
8. **Corrections** go to a new folder and the old one is marked obsolete.

## Timing

About 9 s per frame at 40 samples and 1080p in a studio or bank set, about 15 s in a city set, 6-8 s in night scenes lit by candles; half at 20 samples. A batch of six clips (about 600 frames) took about 1.5 h. Encoding takes about a minute per clip.

## Saving tokens

Frames never travel to the cloud agent: previews, audio and sheets are made where the frames are. Queue verification, renders and encodes together and schedule a check later instead of polling. Review one mosaic image per clip. Check farm state from the heartbeat file and receipts only. Move at most about 25 files per transfer, one transfer at a time.

## What a catalogue should cover (example categories)

Charts up and down; decisions and prices; a news desk with a chroma screen (push-in, fixed, multicamera); banking (deposit, loan with interest, a vault with a crane, a coin rack, price vertigo); trade (an exchange at a stall, taxes); growth (coins growing, towers in a heroic orbit); city and system (a crane over the city, a top-down circular flow). Ideas still missing in the production this came from: supply and demand with scales, a bank run (a growing queue), exports (a container leaving), barter, wages, savings in a piggy bank, a live stock chart, growing debt, remittances.

## Asset index (models, rigs, sets)

Same discipline one level down. For each model, rig, animation and set, store: source and author, licence, scale, neutral pose, thumbnail, and the parts or files it depends on. Prepare a neutral starting state and a preview so assets can be compared without opening each project. **Validate a relocated copy:** copy the library to a fresh folder, open one scene and one clip from there, and run `clip_catalog.py --check`; any absolute path or missing dependency shows up. Only then mark the library reusable.

## Review criteria

- `--check` passes; every clip viewed in at least one frame; the idea is clear without text and without sound.
- Rights and credits complete; no figure with a face or lips unless declared.
- Obsolete clips marked, not deleted; the catalogue sheet shows no black frames.

## Proven vs experimental

- **Proven:** the reuse rules, the batch order (verify, render, encode), the timings, the catalogue categories (27 economy clips and 5 seasonal ones were produced this way).
- **Tested here:** `clip_catalog.py` on a synthetic library of three clips (two valid, one with baked text, an absolute path, a missing frame and a short quiet buffer: it reported all five problems and wrote the csv, markdown and sheet). The relocation check is a procedure, not automated beyond path checks.

## Worked example

```
python tools/brickfilm-kit/clip_catalog.py library/ --out catalog      # output abridged
bad_clip: text or numbers baked into 3D: not reusable (put them in the composition)
bad_clip: dependencies: 'C:/abs/file.ldr' is absolute or leaves the clip folder
bad_clip: 1 missing frames, first 5
3 clips, 5 problems
```
Fix the `bad_clip`, run it again, then use `catalog.md` to pick clips for an edit and write their ids into the EDL ([lego-dynamic-edit](../lego-dynamic-edit/SKILL.md)).
