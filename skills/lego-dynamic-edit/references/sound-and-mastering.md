# Sound for the cut and mastering

## Levels before mastering (dBFS peak)

| Event | Level |
|---|---|
| plate or piece click | -9 to -11 |
| soft thud | -14 to -20 |
| whoosh | -19 to -22 |
| tick | -22 to -24 |
| stamp | -12 |
| brick wall transition | -15 to -19 |
| place ambience (only where the place is visible) | street -44 RMS, arena -38 to -27 |

## Guard

With voice present (+-200 ms), everything else must sit at least 9 dB below it. Measure windows of 20 ms with immediate attack and 150 ms release. Command:

```
python duck_guard.py voice.wav bus.wav --margin 9
```
Report the number of windows measured; a stem with no voice proves nothing.

## Sparse effect tracks are quiet

A mix with only effects and room tone measured about -27 LUFS before mastering. A single `loudnorm=I=-14` pass lifted it only to -20.7 LUFS, because sparse material makes loudnorm fall back to linear gain under the true-peak limit. Compress lightly first, then normalise:

```
ffmpeg -i fx.wav -af "acompressor=threshold=-30dB:ratio=4:attack=3:release=120:makeup=6,loudnorm=I=-14:TP=-2:LRA=11" out.wav
```
Measured result on the example: about -16.7 LUFS at -2.0 dBTP. A stronger compressor plus `alimiter` reached -15.5. After an AAC encode the peak rises by about 0.8 dB: with `TP=-2` the delivered file peaked at -0.8 dBFS in one test; with `TP=-3` it measured -16.5 LUFS and -2.1 dBFS. Aim the limiter 1 dB lower than the delivery ceiling when the target format is AAC. For a mix with a voice, the voice sets the level and a two-pass loudnorm (measure, then apply with the measured values) reaches -14 LUFS.

## Music

Generate once, keep the file and never regenerate it automatically. Find where the track truly ends (a 236 s request ended at about 209.5 s); re-sequence by sections with 0.5 s crossfades, a mirror of the intro as the close, a 2.5 s tail. Silence has a purpose: real silence on a punch line, -10 dB under definitions.
