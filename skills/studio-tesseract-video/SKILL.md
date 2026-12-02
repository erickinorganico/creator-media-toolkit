---
name: studio-tesseract-video
description: "Export a Tesseract timeline and verify render settings, streams, sync, and frame boundaries. Use for previews, render backend selection, or final export checks."
---

# Tesseract video export

## Workflow

1. Check the installed CLI has the required video backend, encoder, codec, subtitle behavior, and color support.
2. Export a short range including the hardest transition with the final resolution, cadence, and audio layout.
3. Probe the result, check actual end frames and sync, then save the full export command and source revision.


Consult the pinned [upstream tesseract-video skill](../../vendor/tesseract/skills/tesseract-video/SKILL.md) for version-specific commands and examples.
