---
name: lego-renderfarm-production
description: "Test one representative Blender frame locally before dispatching a batch."
---

# Brickfilm render batches

1. Test one representative Blender frame locally before dispatching a batch.
2. Use stable jobs with explicit frame ranges, Blender version, dependencies, output path, and resume behavior.
3. Check missing or corrupt frames and bit-depth consistency before encoding sequences.

Use lossless image sequences for interrupted jobs. Check the first, last, and one interior frame for each shot. Resume missing frame ranges and keep a separate preview directory so partial files cannot enter the master.
