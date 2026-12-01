# Deterministic renderer rules

- Draw each frame from `render(t)` with no stored state; compute anything random from a seeded hash of the shot index and frame (for example a CRC32 of `shot-frame`), so a re-render is bit-identical.
- Word anchors: place events at the start time of a given word, not at hard-coded seconds. Rendering reads the word timing file.
- Animate on twos: quantize `t` to `floor(t * 12) / 12` for the cut-out jitter, but keep camera moves smooth.
- Output: render still frames for review, then the full frame sequence, then encode with ffmpeg (x264, crf 18 to 21, yuv420p, faststart).
- Keep a render log with the commit of the shot table, so a later fix re-renders only changed shots.
