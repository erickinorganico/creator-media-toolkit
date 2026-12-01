# Versioned incidents (diagnostic guidance)

Lessons recorded during two long pieces (a long film-style piece and a seasonal piece) in 2026. They are not guarantees about other versions, machines or projects; check the effective renderer and its logs.

- **Many players on one page (HyperFrames 0.8.x):** a page with hundreds of players exhausted resources. Scene segments and trimmed sources reduced load. The useful limit seen was about 35 to 36 videos per page, which is not a product constant. Local packaging also copied outputs and exceeded the limit; a light root avoided copying everything.
- **Range and GPU paths (0.8.x and 0.9.x):** a software rasterizer (SwiftShader) was documented on `--start/--end` range paths despite intending GPU. It was recovered with complete, light roots without CLI range, confirming the D3D11 or GPU path in a real capture. In the 0.9.x case an experimental capture mode was turned off where the test required it. Do not carry flags between versions without measuring and do not modify packages to force results.
- **Temporary space:** one job needed about 14 GB and failed with 5 GB free. Measure the current case's space; do not turn 14 GB into a universal requirement.
- **Measurement:** fast-seek AAC and resampling phases produced false offsets; clipping measured on resampled mono produced false positives. Use full decode on a common clock and native channels.
- **Magenta leak:** `screen` over YUV changed an amber leak. Mixing in RGB or gbrp and reviewing the output fixed it.
- **Join:** a TS join advanced 67 ms. Explicit durations and verification of frames and audio fixed it; total duration is not the only proof.
- **Incremental fix:** five effect windows needed 25.833 s of GOP re-encoded in 170.16 s, with the rest and the audio copied. This is evidence of an effective strategy, not a promised ETA.
- **Diverging skills:** changing one canonical copy did not update the producing profile automatically. Compare content and links in every effective destination, keeping backups and reconciled customizations.

A performance test for a new project belongs in its project record; it needs no private films, voice or histories.
