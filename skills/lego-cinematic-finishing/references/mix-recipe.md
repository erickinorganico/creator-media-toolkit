# Mix recipe

1. Voice: loudnorm to about -16 LUFS on its own, no other processing.
2. Music: -12 LU under the voice, EQ -4 dB at 2.5 kHz (wide), ducking -8 dB while the voice speaks (side-chain or an envelope from the voice file). Silence on punch lines, -10 dB under definitions, a 2.5 s tail.
3. Effects: placed by `mix_cues.py` from a cue JSON. Place build clicks with the `clicks` block: one random file per time, never the same twice in a row, pitch +-3 %, level +-2 dB. Ambience only where the place is visible.
4. Sum into a bus, then:

```
python duck_guard.py voice.wav bus.wav --margin 9      # median of the rest minus the voice ~ -14 dB
```
5. Master in two passes (measure, then apply with the measured values):

```
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-2:LRA=11:print_format=json -f null -
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-2:LRA=11:measured_I=...:measured_TP=...:measured_LRA=...:measured_thresh=...:offset=...:linear=true out.wav
```
6. Decode the delivered mp4 fully and measure again.

Sparse effect-only tracks need a compressor before loudnorm (see lego-dynamic-edit, sound and mastering).

## Procedural effects that need no library

Numpy, 48 kHz mono: pink noise filtered for room tone; a decaying 58 Hz sine plus noise for a thump; a pitch glide for a fall; a 120 ms noise burst with a high-pass sweep for a whoosh; a short 2-4 kHz click with 15 ms decay for a plate; filtered noise bursts every 0.75 s for press flashes. Layer them at the peak levels listed in lego-dynamic-edit.
