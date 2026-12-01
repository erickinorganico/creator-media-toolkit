# Sound for history reels

- Voice: one take, normalized to about -16 LUFS before mixing. Splice fixes with 12 ms ramps.
- Music: one cue per section; duck 9 dB under voice (attack 30 ms, release 350 ms).
- Foley and effects: one sound per visible action. Fades 4 ms at the head and 40 ms at the tail to avoid clicks. Peaks around -14 dBFS for hits, -24 to -32 dBFS for textures.
- Sourcing: use CC0 collections or recorded samples; log the file name, source URL and license. Measure each sample (loudness and spectral character) before use.
- Master: 2-pass loudness normalization to -14 LUFS, true peak under -1 dBTP, AAC 192k.
