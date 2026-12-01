---
name: audiovisual-production
description: "Control a media production from brief to versioned master: sort a request into writing, footage, design, motion, audio or finishing, find which outputs and layers a revision touches, redo only those, render and recover safely, and verify and package the result with a changelog. Use for revisions, fixes (music, voice, format, a shot, captions, an effect), long renders, handoffs and delivery control, with any renderer. It does not choose style. For cutting recorded footage pick professional-video-editing; for the mix pick audio-workflow; for frame-by-frame animation checks pick code-animation-qa."
---

# Audiovisual production control

Turn an approved direction into an editable, reproducible, reviewable video, and keep it that way through revisions. Style (genre, palette, type, soundtrack, emotional tone) comes from the brief or a style skill; this skill decides what to redo, in what order, with what proof.

## Use it when / do not use it when

| Situation | Use |
| --- | --- |
| A revision to an existing piece (new music, new voice, new format, one shot, captions, an effect) | This skill, starting at step 3 |
| A new piece with several departments (script, footage, design, motion, sound, finishing) | This skill for sequencing, plus the specific skills below |
| Cutting recorded footage | [professional-video-editing](../professional-video-editing/SKILL.md), [intent-driven-cuts](../intent-driven-cuts/SKILL.md) |
| Mixing or sourcing sound | [audio-workflow](../audio-workflow/SKILL.md) |
| Transcripts | [auditable-local-transcription](../auditable-local-transcription/SKILL.md) |
| Animation made in code | [code-animation-qa](../code-animation-qa/SKILL.md), [motion-studio-method](../motion-studio-method/SKILL.md), [hyperframes-tesseract workflow](../../workflows/hyperframes-tesseract.md) |
| Final checks and package | [delivery QA](../../workflows/delivery-qa.md) |

## Evidence tags

**Proven**: recorded incident or measurement. **Applied**: used on real pieces, approval not recorded. **Upstream**: documented by a pinned tool. **Experimental / Not verified**.

## Inputs and tools

- The brief, the latest **approved** source of every layer, the project manifest and any previous receipts (job IDs, hashes, QA records).
- [`tools/invalidation-plan/invalidation_plan.py`](../../tools/invalidation-plan/invalidation_plan.py): which layers a change invalidates.
- [`tools/edit-review/edit_review.py`](../../tools/edit-review/edit_review.py): contact sheet, cut strips, loudness and black/freeze report.
- [`vendor/ffmpeg-skill`](../../vendor/ffmpeg-skill/SKILL.md): `render.py project.json --cache DIR` reuses unchanged stages; `check.py --platform`; `export.py`; `join.py`; `verify.py` (runs the whole toolchain on your own files).
- The renderer chosen in the brief ([HyperFrames](../../vendor/hyperframes/), [Tesseract](../../vendor/tesseract/), Remotion, Blender): read its own skill and local schema before editing its files. Tools by task are in [tools by task](references/tools-by-task.md).

## Procedure

1. **Sort the brief.** Split it into writing, footage, design, motion, audio and finishing. For each, name the affected outputs (master 16:9, vertical, captions, cover, stems) and who owns it. One owner per master.
2. **Start from the latest approved source.** Read the manifest and the last receipt. Say in one sentence what the requested revision changes and what must not change (duration, script, voice, accounts, model, tool). Do not change those because an install or tool made it easy. Paid services and publishing need their own authorization.
3. **Record the inputs.** In the manifest: paths, SHA-256, duration of the approved script, voice take and alignment, music, sources and credits, references, master; resolution, fps and tool versions. A change updates the current entry and its dependents first. Never leave a timeline wired to an old voice as if it were current.
4. **Plan the invalidation.** Run `python3 tools/invalidation-plan/invalidation_plan.py music` (or any combination of `script`, `voice`, `dialogue_cut`, `format`, `music`, `sfx`, `effect_windows`, `shot`, `source_grade`, `captions`). Combined changes are resolved together: a layer invalidated by one change cannot be listed as reusable by another. The table in [operations and delivery](references/operations-and-delivery.md) is the human-readable version; the contract and real dependencies decide.
5. **Pilot a risky or new recipe.** Before a long render with a new technique, produce a short sample that includes the hard case (a mask, an internal cut, a silence, an effect and its mix). Check entry, middle and exit and consecutive frames. Reuse a pilot when inputs and recipe are identical; an audio-only change does not need another visual pilot. The pilot's length depends on the case.
6. **Render safely** ([render and recovery](references/render-and-recovery.md)): reconcile running processes and receipts first, validate inputs, check disk and CPU, never duplicate a live batch, never edit sources while it reads them. Estimate time only from a recent measurement on this machine and recipe.
7. **Redo only what is affected.** Replace or remux audio only when picture and timing are unchanged. For a localized visual defect re-render the GOP window or segment from a base without the defect and copy the rest when parameters and keyframes allow. A format change or a global clock change recomposes what is affected; it is not patched.
8. **Verify the exact file** in three states (implemented, verified, approved): [QA and acceptance](references/qa-and-acceptance.md). Verify what changed and its joins; cite the earlier QA of untouched layers by hash.
9. **Package and log.** Export a versioned master with captions, credits and a concise changelog that can be checked against the brief: file, hash, duration and frame count, editable project, dependencies, sources and licenses, what changed, checks run and their coverage, limits. Keep earlier versions.

## Uncertainty and blockers

- After a timeout, reconcile the same job ID, log, partial output and receipt before repeating. Do not duplicate an uncertain generation or upload. A provider's refusal is not worked around.
- If a tool cannot do an operation, keep the reviewable result or script and use the authorized operator; do not change accounts, permissions or backend to route around the block.
- Do not exhaust the time budget exploring every repository or rewriting infrastructure when a proven route is sufficient.
- Ask only for a missing human decision, showing the concrete result; an authorization already given is not requested again, and elapsed time never substitutes for it.

## Style and capability rules

- Choose composition, framing, camera, transitions, texture and sound for their function. Do not apply a LUT, grain, glitch, shake, font or whoosh to every job. A clean shot can be the better shot. When a specific effect is requested, open its reference and verify it in motion.
- Load specialist skills only for the task at hand. Do not replace the renderer's own skill or copy its plugins into your project. Verify its availability and capability in the active profile; a PNG, a script or an empty project does not prove an exported animation.
- Deterministic composition: time from the timeline, fixed seeds, no hidden clocks or playback dependence. For a new recipe compare a direct seek with sequential playback at the same instant. For 3D keep the native project and the export; layered camera and parallax must be seen moving.
- A kit default (sound bank, palette, grain, resolution, font) never replaces a human decision.

## Review criteria (pass/fail)

1. The manifest names every input of the master with a hash, and the master's fingerprint covers inputs, recipe and tool version.
2. Only invalidated layers were rebuilt; untouched layers are cited by hash and receipt.
3. Metadata matches the brief: dimensions, fps, frame count, duration, tracks and channels.
4. Decode is clean; every join checked by frame count, presentation timestamps and audio clock; copied suffix identical.
5. Opening, closing, beats and risk frames opened in the final MP4: faces, readable text, duplicated text, fonts, mask halos, repeated shots, foreign logos, black frames.
6. Masks, cameras, overlays and transitions reviewed over consecutive frames or entry, middle, exit playback.
7. Color compared original against final at the same time per source.
8. Audio: relevant diction, text integrity, sync, transitions; LUFS, peak and clipping measured after encoding; listening coverage declared.
9. The three states are reported separately; approval is a person's decision linked to this version.
10. Credits, licenses and the changelog match the final file.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Reconciling jobs before retrying; measure disk before a heavy job (one case needed about 14 GB and failed at 5 GB free; the figure is the case, not a rule) | Proven (recorded incident) |
| Light project roots or scene segments when hundreds of players overloaded a single page (about 35 to 36 videos per page was the limit observed in that case, not a product constant) | Proven (recorded incident) |
| Localized GOP-window repair: five effect windows needed 25.833 s of GOP re-encoded in 170.16 s with the rest and the audio copied | Proven (one case; not an estimate for others) |
| Dependency-driven partial rebuild via `invalidation_plan.py` | Applied |
| Pilot-before-long-render | Applied |
| Flags carried over from one renderer version to another | Not verified; revalidate per version |

## Worked example

Request: "swap the music, the client wants it calmer, and the vertical needs a shorter ending."

1. Sort: audio (music), footage/finishing (ending trim, vertical only). Outputs: vertical master and its stems; the 16:9 master is untouched.
2. Source: the last approved vertical master v3 and its manifest.
3. `invalidation_plan.py music dialogue_cut` shows the mix, word timing, captions, anchored graphics and SFX placement to redo; reusable: source selection and approved music re-fitted in length.
4. Pilot: 12 s around the changed ending with the new bed, voice and captions.
5. Render only the vertical; reuse the 16:9 receipt.
6. Verify: strips at the new ending and the join, loudness report, five listening rows, hash of the new master.
7. Package v4 with a changelog: "calmer bed (new track, credits updated), ending trimmed 1.8 s, captions re-timed."
