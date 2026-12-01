# QA and acceptance

## From the real file

- **Metadata**: dimensions, FPS, frame count, duration, tracks and channels, and their relation to the current contract.
- **Decode**: no errors in new material; keep valid evidence of the identical parts; always verify the joins of new finishing.
- **Image**: open the start and end, beats and risks in the final MP4. Look for cropped faces, illegible or duplicated text, wrong fonts, mask halos, repeated shots, foreign logos or reviews, and black frames. Automatic detection produces candidates: an intentional black pause is not a failure.
- **Motion**: review consecutive frames or entry, middle and exit playback of masks, cameras, overlays and transitions. A lone contact sheet does not detect shake or trails.
- **Color**: compare originals and finals at the same time by source and at cuts. Protect intent, skin, blacks and highlights and the brief's exceptions; a hex code or a LUT name does not make a color correct.
- **Audio**: relevant diction, text integrity, sync and transitions; listen or analyze representative windows and measure LUFS, peak and clipping after encoding. State the limits of listening.

## Reliable measurements

Full decode on a common clock for audio correlation; clipping on native stereo channels; real luma of grain plates; RGB or RGBA for leaks; scene detection combined with frames for cuts; at joins, frames and PTS, the audio clock and the frames copied from the suffix. Do not promote a detector candidate to a failure without reviewing its context. These checks are what [`edit_review.py`](../../../tools/edit-review/edit_review.py) automates.

If only one layer changed, repeat its QA and its joins; cite the hash and receipt of intact layers. A proof is not reused after its recipe or inputs change. A synthetic test checks the code, not the emotion of a video.

## Three states

1. **Implemented**: sources and export of the change exist.
2. **Verified**: a described coverage of the exact file was inspected or analyzed; detail sampling against full playback.
3. **Approved**: a human decision tied to that version and scope.

A technical PASS does not create the third. Do not declare delivery from a PID, lint, metadata or a script that did not run. Keep originals, the editable project, licenses and credits, and hashes. Authorization to publish differs from approval of the edit.

## Maintenance of scripts and skills

Check new scripts for syntax before a long operation. When you copy a skill or tool between environments, compare content and links in every destination actually used; a change to one canonical copy did not update another profile in one recorded case. Keep backups and reconciled customizations. Structural validation or a deterministic self-test is not an evaluation with a model and not production.
