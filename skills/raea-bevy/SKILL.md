---
name: raea-bevy
description: "Inspect the selected Raea and Bevy versions and confirm a minimal scene builds locally."
---

# Raea and Bevy scene workflow

## Workflow

1. Check the compatible SDK and backend, then test a minimal stage using the same lights and camera as the intended scene.
2. Load one local mesh and one material before adding animation. Define scene units, field of view, and output bounds.
3. Check camera at start and end, drift after seeking, and deterministic asset loading during headless render.


Use the pinned [Raea source](../../vendor/rea) to inspect the renderer and SDK. Work from the matching examples for the installed version.
