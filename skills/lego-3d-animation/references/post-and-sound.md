# Post and sound for a brickfilm on twos

## Picture

1. Rendered odd frames (1, 3, 5...) are read at 12 fps and written at 24 fps: `fps=24` after the input. On Windows builds of ffmpeg `-pattern_type glob` does not exist: use the concat demuxer with a duration per file, which also tolerates odd numbering (`tools/brickfilm-kit/post_twos.py` does this).
2. Filter order: `fps=24` -> (scale if needed, lanczos) -> `vignette=angle=PI/5:mode=forward` -> `noise=alls=4:allf=t` -> `pad=1920:1080:0:138:black` (a 1920x804 picture) -> `fade in 0.4 s`, `fade out 0.5 s`.
3. End card (optional): a still held 1.6 s with a 0.35 s fade in; concat after the main part.
4. Mux: H.264 about 13 Mbps (`-b:v 13M -maxrate 16M -bufsize 26M -preset slow -tune grain`), AAC 256k, `+faststart`. About 26–29 MB for 19 s. Test frames smaller than the delivery width are scaled up so you can see a full cut from a cheap render.
5. Light finish for rendered footage that carries its own light: `eq=contrast=1.04:saturation=1.07,vignette=PI/7,noise=alls=2`. No heavy grain or bloom on faces.

## Original music (no samples)

Synthesised or licensed music only. A composition that worked at 120 BPM: calm (pad + bells) -> idea (rising arpeggio) -> magic (riser) -> playful groove while pieces assemble (marimba + sub + shaker) -> 0.9 s of silence before the hit -> impact -> techy start-up -> warm resolution -> a simple I-IV-V cadence and a bell on the end card. Sync accents with `t = (f - 1) / 24`.

## Effects and mix

- One cue list (`mix_cues.py` format): events with time, file, level and optional loop/fade; a `clicks` block places a different file per landing with +-3 % pitch and +-2 dB level so twenty pieces do not sound like one sample.
- Reference levels (dB relative to full scale before the master): room tone -34 with 0.4 s fade-in; brick clicks 0 (about 5–6 dB above the music); music -2; cut whoosh -26; launch whoosh (every third piece) -24; idea ding -18; impact -3; blips -18; end-card chime -16.
- Master in two passes: loudnorm measure then apply `I=-14:TP=-2:LRA=11:linear=true`, then a limiter. 48 kHz stereo.
- Audio duration = rendered frames / 12 + end card.
- Credit every CC0 effect in a credits file even if the licence does not require it.
- Voice (if any): one take per line, never regenerate, add it as an event at about -6 dB, and keep everything else at least 9 dB under it (`duck_guard.py`).
