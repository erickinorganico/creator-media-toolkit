# Mix recipes (commands and numbers)

Commands marked "ran" were run on synthetic audio with FFmpeg 6.1 while writing this page; all numbers are starting points to check against your own material by ear and by measurement.

## Voice

```sh
# light clean-up: high-pass 80 Hz + gentle compression (medium adds de-esser and denoise; strong for bad material)
python3 vendor/ffmpeg-skill/scripts/audio.py talk.mp4 --voice light -o talk_clean.mp4
# EQ for a muffled voice (ran): high-pass 80 Hz, -3 dB at 250 Hz, +3 dB at 3.5 kHz, +2 dB shelf at 10 kHz
python3 vendor/ffmpeg-skill/scripts/audio.py voice.wav --eq highpass:80 --eq peak:250:-3:q=1.2 --eq peak:3500:+3:q=1 --eq highshelf:10000:+2 -o voice_eq.wav
# denoise only (afftdn); tune the floor if it chirps
python3 vendor/ffmpeg-skill/scripts/audio.py talk.mp4 --denoise --denoise-strength 25
```

Mono phone audio into a stereo deliverable: add `--stereo` (mono goes to both sides at about -3 dB each) before music or ducking.

## Music under speech

```sh
# helper: bed at -18 dB, ducked 12 dB under speech, bed fades out for 3 s (the voice does not)
python3 vendor/ffmpeg-skill/scripts/audio.py talk.mp4 --music bed.mp3 --music-volume -18 \
  --duck --duck-amount 12 --duck-attack 20 --duck-release 400 --music-fade-out 3 -o talk_music.mp4
```

Plain ffmpeg sidechain version (ran): the voice keys the compressor on the music.

```sh
ffmpeg -i voice.wav -i music.wav -filter_complex "
[0:a]asplit=2[v][sc];
[1:a]volume=-14dB[m];
[m][sc]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[duck];
[v][duck]amix=inputs=2:duration=first:normalize=0[a]" -map "[a]" mix.wav
```

Numbers: attack 20 ms and release 400 ms are the helper's defaults; lengthen the release if the bed pumps. Bed about 11 dB under the voice (range 9 to 14 dB), ducked further under dense words. The first 1 to 2 s of a short are often quieter, with the beat landing on the second line. Pumping check: listen to the bed during the pause after a sentence; it should return smoothly, not surge.

## A baked envelope for B-roll (vlog)

When the bed should rise on speech-free B-roll: render the bed as one 16-bit PCM WAV with a gain envelope and give it a new name per render (`bed_v3.wav`) so the editor never serves a cached old file.

| Moment | Level |
| --- | --- |
| Full level on B-roll and speech-free moments | about -16 LUFS |
| Under speech | about 14 dB below full (about -30 LUFS against a -16 LKFS voice) |
| Rise | 1.2 s, starting about 0.9 s before the B-roll (inside the speaker's tail room) |
| Fall | 1.0 s, ending as the next sentence starts |
| Crossfade between cues | 2.5 to 3 s |

Check the levels per section after rendering (speech about -30, B-roll about -15 LUFS). One library edit began fading 25 s before its end and killed the B-roll it was meant to lift: ask for a longer edit and cut it yourself with your own fade. Make sure the bed is audible: a template's music track can be silenced by a track-level effect. **Upstream.**

`audio.py` can apply a time-based envelope: `--gain-point 12.0=-6 --gain-point 14.0=0 --gain-envelope-target music`.

## Per-line levelling for synthetic or recorded narration

Level each voice line to the same integrated loudness, then limit only the peaks:

```sh
python3 vendor/ffmpeg-skill/scripts/loudness.py line_07.wav -I -18 --tp -3 -o line_07_norm.wav
python3 vendor/ffmpeg-skill/scripts/audio.py mix.wav --limit --limit-mode true-peak --limit-ceiling -1.5 -o mix_limited.wav
```

Scaling a whole line to its loudest peak made one line 5 dB quieter than the others.

## Loudness to target

```sh
# measure first (ran): integrated, range, true peak
ffmpeg -hide_banner -nostats -i mix.wav -af ebur128=peak=true -f null -
# two-pass normalize with the helper (video stream copied)
python3 vendor/ffmpeg-skill/scripts/loudness.py master.mp4 -I -14 --tp -1.5 -o master_norm.mp4
# platform conformance
python3 vendor/ffmpeg-skill/scripts/check.py master_norm.mp4 --platform reels
```

Typical numbers: -14 LUFS (YouTube, Spotify, social), -16 (podcast), -23 (EBU R128 broadcast). One production pipeline reached -14 LUFS at the final mux with `volume=1dB,alimiter=limit=0.89` and measured the encoded file afterwards (**Applied**). A limiter set at the sample peak does not guarantee the true peak: use `--limit-mode true-peak` when a ceiling in dBTP matters, and re-measure.

## Sound effect placement

1. Find the event inside the file: `earshot make` prints `peak at 0.30 s`; for any file use a loudness envelope (`astats` per window, or a waveform) to find where the event happens.
2. Place the file so its event lands on the frame: file start = target time minus peak offset. A riser ends on its peak, so it starts its own length before the reveal.
3. Short stop before a reveal: cut the music 0.15 to 0.5 s, then return on a hit.
4. One level family: sounds made together as one set are levelled against each other (a first balance to mix from; in one scene's set the bed came out 9 to 16 LU below the actions).
5. For a repeated action ask for several takes (6 to 12 for things a game repeats) so the repeats are not identical.

Typical lengths (earshot's catalog notes): interface sound 0.2 to 0.7 s, motion tick 0.04 s, thump 0.06 to 0.09 s, logo hit about 0.3 s, whoosh about 0.4 s, riser about 2.5 s.

## Continuity

- Room tone: record 20 to 30 s of the room at the start of a shoot. Loop or crossfade it under cutaways and wherever dialogue joins create digital silence.
- Pre-mix each scene's effects into one clip when your editor cannot overlap clips on one track; place it at the scene start.
- After inserting or removing time, shift every later cue: captions, music, effects and any anchors derived from word times.

## Checks

- Phase: subtract left from right (`-af "pan=mono|c0=c0-c1"`); a near-silent result means dual mono, a loud one means two different sources.
- Spectrum: compare band levels over 20 s of speech below 300 Hz, around 1 kHz and above 3 kHz.
- Clipping per native channel with `astats` before any downmix.
- Sync on the exported file with a full decode (re-run `sync.py` on the output and expect an offset near 0).
