# Sound for a stickman episode

Three layers anchored to the same timeline the shots use: **voice** (one take), **music** built per cue, **effects** pinned to words and actions. Anchors come from `timeline.json` (`T`, `DUR`, `VO`, captions) generated from the engine, so music and effects land on the same instants as the picture.

```text
node timeline.mjs <episode>                 -> project/timeline.json
python audio_<episode>.py   (cwd = project) -> assets/audio/music.wav, fx.wav
python mix.py ...                           -> render/<ep>/mix.wav  (-14 LUFS, true peak -1.2 or lower)
```

## Voice

- The narrator is always in front. If a stretch loses the voice, lower that cue; do not raise the voice.
- Generate once. Reuse the master audio whenever only the picture changes. To change a few lines, generate only those, in one take, and splice them into the approved take with cuts at silences and 12 ms ramps; recompute timings only in the affected zone. The reference run cost about 1,100 credits instead of about 3,100.
- Dramatic silence: cut at an existing gap (`silencedetect`), insert silence with 30 ms fades and shift later timings (trim the `end` of the word that crosses the insertion point).
- Dialogue by another character without a new voice: process only those spans of the take (about -3 semitones: `asetrate=44100*0.84,aresample=44100,atempo=1.1905`, `highpass=110`, a short echo `aecho=0.8:0.5:35:0.15`, plus 6 dB for a whisper). Pad every processed span to its exact length (`apad,atrim=0:<exact>`): `atempo` leaves about 30 ms per span and the error accumulates against the captions. Keep the unprocessed voice in the review folder.
- A phrase rescued from a supplied clip: separate vocals (an MDX-style vocal separator), locate the phrase with word timestamps, insert it at the same level as the line it replaces. If the clip is a commercial song, note the content-ID risk.
- Rates: about 2.4 to 2.9 words per second; about 16.5 to 19 credits per second of speech on the provider used.
- Scribe-style alignment quirks: the final word before a pause can run 0.3 to 0.4 s late and the last word's `end` stretches toward the silence. If the voice-over-bed check goes negative at one isolated word, confirm with `volumedetect` before touching the mix, then correct `start/end` in the words file.

## Music by cue (and why it is not "a track")

Each script block has its own cue. The reference kit synthesized music with numpy and scipy: pad (detuned saws plus a filter), piano, arpeggio pulse, drum, low boom, riser, accordion tone and a polka, crystals, stab, rain. Pattern per block:

| Moment | Music |
| --- | --- |
| What happened | Minor and dark |
| The rise | Rising pulse |
| The "what if it did?" question | A hit |
| What did not happen | Major and warm |
| The twist | Reflective pad |
| Closing | Piano, then a final hit |

Rules: silence before the hit; the riser starts on the previous word and the boom lands on the word; a continuous low drone with gaps at the weakest words (whispers, sentence endings) so the pauses never fall to -50 dB ("dead air" was a recurring review note); the music does not compete with the voice (low-pass the pad and sidechain).

Recorded vs synthesized: the channel that produced this kit built its music and many effects by code (zero licensing questions) and used recorded effects from CC0 libraries for impacts and ambiences. Other channels in the same studio required recorded, licensed effects only. Choose per project and document it. The pinned `sound-effects` skill in `../../../vendor/barty-motion-graphics/skills/sound-effects` ships a CC0 kit (whoosh, click, pop, riser, impact, tick) and a measured pass (`scripts/sound_pass.py --video silent.mp4 --cues cues.json --music track.mp3 --manifest ../sfx/manifest.json --out outdir`, needs librosa, soundfile, scipy, matplotlib) that writes a `CREDITS.txt`; its default mix target is -16 LUFS, so override it to -14 for shorts that follow this skill.

## Effects: one per visible action

Cloth, bottle, bills, shutter, steps (on each footfall), a ball in a net, a label pop, a title whoosh, a heavy bass hit on the reveal, a rattle before the twist, a boing on a jump, a squeal when something cuts out. Add one ambience per place (crickets, birds, waves, cars). Ambiences are granulated so the loop is not audible. Pin one-off sounds with `X.add(file, T['anchor'], gain)`.

If the cue times come from the same constants as the animation, moving a beat moves its effect. A cue that lands on a word leaves it under 8 dB over the bed: lower the cue to 0.12 or less or move it after the word. After a whisper the provider's `end` is long; place braam, error or whoosh after it and lower any heartbeat or rain to about 0.16 to 0.18.

Hits go in the narrator's silences. If an impact falls within 0.2 s of a word, trim its tail by about 0.3 s and put the big tail after the word. Keep an impact's tail to 1.2 s or less when the narration comes back in under 1.5 s.

For recorded effects, `../../../vendor/earshot` can rank and trim locally: `earshot rank "<description>" <category>/ --top 3`, `earshot find <file> "<event>" --top 3`, `earshot realness <file>`. Do not call its bank sounds "original recordings".

## Mix chain (`mix.py`)

1. Voice delayed by `VO` (0.5 s); high-pass 70 Hz; a soft compressor (threshold 0.12, ratio 3).
2. Bed = music x 0.24 + effects x 0.45; high-pass 60 Hz, a low-shelf cut of about 4 dB at 150 Hz and 3 dB at 160 Hz for a clean bed.
3. Sidechain bed under the voice: threshold 0.015, ratio 10 (up to 20 in the shorts that use it), attack 8 ms, release 300 to 400 ms. The bed drops about 10 dB during narration.
4. Sum, then **two-pass loudnorm** to -14 LUFS integrated, true peak -1.2 (use -2.0 when the mix is later encoded to AAC, because AAC raises the peak by up to about 0.7 dB), LRA 11.
5. Pad the voice with `apad` to the video duration; loop short beds with `-stream_loop -1`.

Check: `python measure.py render/<ep>/mix.wav` (or `ffmpeg -i ... -af ebur128=peak=true -f null -`) must give -14.0 LUFS and a peak at or below -1.2. Then a ducking check: voice at least 8 dB over the bed in every half-second before the sidechain.

When the audio is approved, save the mix as a lossless master. From then on a picture-only change re-renders and encodes with that master: zero credits and zero audio changes.

## Mistakes that already happened

- "Effects cover the narrator": solved with a strong sidechain, the bed at 0.24 and 0.45, and lowering the offending cue.
- A generic synthetic "oh mom!" from the provider was not convincing; it was rescued from the supplied clip.
- A thud on a word left it under 8 dB.
- Voice and bed disagreeing at a spliced join: measure the joins.
