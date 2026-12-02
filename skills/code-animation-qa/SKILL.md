---
name: code-animation-qa
description: "Inspect code-rendered video for motion, framing, typography, and compositing defects. Use for contact sheets, frame strips, or preview-to-export comparisons."
---

# Code animation qa

Render contact sheets and frame strips around transitions. Check anchor drift, camera overscan, exposed mask edges, limb flips, alpha ghosts, flashes, letterforms, and legibility. Compare the same frame on consecutive deterministic renders if motion differs between preview and export. Record timecodes, actual versus expected behavior, and the pass used to verify each correction.

## Workflow

1. Freeze frame rate, dimensions, and scene version. Render the first, last, and every scene boundary plus two frames on either side.
2. Compare identical timestamps after a cold seek and sequential playback. Inspect mask edges, transform overscan, continuity, and text crops at delivery size.
3. Record timestamp, visible defect, suspected layer, and rerender result. Inspect the encoded output as well as native previews.

## Review artifact

Use a row per defect with frame or timecode, scene or layer ID, expected output, observed output, and the smallest correction. For a 30 fps source, a one-frame miss is about 33 ms. Inspect the same event at normal speed before treating a frame difference as perceptual failure. Compare different render versions at the same frame count, resolution, and color treatment.

For clip metadata, use the repository's [delivery QA](../../workflows/delivery-qa.md). For seek testing and timestamps, see [cut and sound QA](../history-sound-transitions/SKILL.md).

### Frame checks

Sample the frame before contact and the frame after it when reviewing geometry. For a cut at 4.000 s in a 30 fps timeline, inspect frames 119–121 using zero-based indices. If an overlay flashes on only one path through the timeline, check initialization and random state before tuning the transition.
