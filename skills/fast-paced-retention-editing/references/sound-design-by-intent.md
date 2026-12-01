# Sound design by intent

Sound is judged before picture polish: sound, rhythm, camera, direction, in that order. The rule behind every table below: **a sound exists because something visible happens, or because silence is needed.** If you cannot name the visible cause, remove the cue.

## 1. One timeline for picture and sound

Keep a single cue list (the `sound_cue`, `sound_cue_offset_ms` and `music_state` columns of the [beat map](beat-map.md), or a `timeline.json`) and let the picture, the captions, the music and the checks all read it. Notes such as "the title enters one beat late" or "hold the end one second longer" then become one-line edits to the file with no regeneration.

```json
{"dur": 30.0, "fps": 30, "bpm": 120, "seed": 7,
 "cues": [
   {"t": 0.00, "kind": "hit",  "visible": "title enters",         "sound": "impact, soft"},
   {"t": 9.60, "kind": "hero", "visible": "the key number lands", "sound": "impact after 1 s of silence"}],
 "texts": [{"t0": 2.1, "t1": 4.4, "text": "..."}]}
```

## 2. Cue types, sounds, offsets, relative levels

Levels are relative to the voice at 0 dB. They are starting points taken from shipped mixes; correct them by measurement (section 5).

| Visible cause | Sound | Timing | Starting level |
| --- | --- | --- | --- |
| Frame 0 of a short, headline already on screen | low sub hit (about 1.2 s) plus a short impact | on frame 0 | impact about -5 dB; sub about -1 dB |
| Each new beat or wipe | whoosh | starts about 0.2 s before the move (about 6 frames at 30 fps), length matched to the move | never louder than -9 dB under the voice |
| Counter or number building | one riser, then impact, then ticks during the count | riser (about 1.1 s) ends on the impact; ticks fade as the count settles | riser -8, impact -3, ticks -6 falling to -14 |
| Chip, label or small UI appears | click | on the frame it appears | -4 |
| Title or headline appears | soft ding | on the frame | -7 |
| Icon or hero object appears | click plus faint shimmer | click on the frame | -6 / -15 |
| Final question | swell 0.8 s before, then ding | | -6 / -8 |
| CTA | shimmer plus click | | -6 |
| Typing | quiet loop trimmed to the typing duration | | very quiet |
| Error, glitch, glitch transition | short digital glitch | on the frame | -10 |
| Object contact (a hand sets something down) | the real material sound of that object | on the exact frame the contact starts | per object |
| Paper, page, tear, ink, bars, punchline pauses | material sounds, see [history-sound-transitions](../../history-sound-transitions/SKILL.md) | | |
| Cut to a new subject or time | the sound of the thing that appears, or J-cut audio; whoosh only if something moves fast in frame | | |

Rules:
- Whoosh under 10 percent of all cues. A whoosh on every cut or every text sounds cheap and was rejected twice. In one production, effects at about -16 to -21 dB RMS plus a whoosh on every text "masked the narration, too loud and meaningless"; the fix was to build the mix from the timeline with a guard of at least 9 dB under the voice.
- Vary takes inside a category; repeated identical takes sound robotic.
- Place each SFX by its **measured peak**, not by the file start (an impact whose peak is 30 ms into the file starts 30 ms before the picture hit). Goal: 0 ms between the visual hit and the audio onset.
- A riser **ends** on the next hit. A whoosh **starts** early and its peak crosses the cut.
- One sound per cue; a pile of layers on every action turns to mud.
- Foley matches material: paper, wood, metal and glass do not share a sound.

## 3. Layers, silence and music

1. **Three layers:** ambience (room tone, a bed), foley (the actions), music. Voice outranks SFX outranks music.
2. **Silence:** at least **two real silences** before the turn or the peak. For a joke, cut the music about 40 dB for the punchline and for about half a second after it. The first sound after a silence is among the most important in the piece.
3. **Music state per section:** write it in the beat map (`dry`, `pad in at -26 dB`, `ducked 10 dB`, `out over 1.2 s`). Before a climax drop the music to about 18 percent of its level ("stillness"), then bring it back on the hit.
4. **Ducking:** voice-driven. Reference values from shipped mixes: music -9 to -11 dB under voice with a 30 ms attack and 350 ms release; or the music bed at about 0.17 of full level with sidechain compression. Never process the voice.
5. **Rhythm of sound:** vary it. One clear acceleration, one clear slowing and one breath; do not cut on every beat of the music.
6. **Sound as a transition:** at least twice, use a J-cut (the next scene's audio enters 0.3 to 1 s early) or an L-cut (the previous voice or sound continues).
7. **Bass:** keep 20 to 120 Hz about 3 dB below the rest so phones do not pump.
8. **Voice** about 10 dB above music; compress lightly. Verify every spoken line against the script with speech recognition after the final mix. Write numbers as words in the TTS text and as digits in the caption.

## 4. Beat grid (when music matters)

- Measure the beats of the track, then cut against them: big cuts and reveals land on beats. If the picture timings are fixed, slide the music start (search offsets; keep the one with the smallest cut-to-beat error) and report the error per cut in ms.
- Beat trackers sometimes lock onto the off-beat. Low-pass the music under 120 Hz, plot it against the beat lines for the first 4 bars and compare with the kicks; shift the whole grid by the median offset if they do not sit on the lines.
- For a score composed for the piece, compose it on the same grid: scenes are whole bars and each slam is a beat. [`vendor/mort1d-motion-graphics`](../../../vendor/mort1d-motion-graphics/skills/motion-graphics/SKILL.md) does this end to end.

## 5. Mix, master and measurement

Target for social video: **-14 LUFS integrated (plus or minus 1), true peak at or below -1 dBTP** (-1.2 to -1.5 in the shipped scripts), AAC 48 kHz stereo. The pinned sound-effects skill uses a more conservative **-16 LUFS and true peak below -4 dBFS**; that is a valid choice if you want headroom on phone speakers. Pick one and say which in the delivery note.

```sh
# two-pass loudnorm: measure first, then apply
ffmpeg -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json -f null - 2> loud.txt
ffmpeg -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 mix.wav

# sidechain ducking in ffmpeg (music under voice)
ffmpeg -i voice.wav -i music.wav -filter_complex \
 "[1:a]volume=0.17[m];[m][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=350[d];[0:a][d]amix=inputs=2:normalize=0[o]" \
 -map "[o]" ducked.wav

# measure the exported MP4, not the WAV
ffmpeg -nostats -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
ffmpeg -nostats -i final.mp4 -ac 1 -af ebur128=peak=true -f null - 2>&1 | tail -12   # mono check
```

Numeric checks used in shipped reels: voice band energy ratio 0.35 to 0.55, low band under 0.3, onsets 1.3 to 1.9 per second, at least 70 percent of hard cuts with a sound within a few frames. These match the reference reels analysed; they are descriptive, not laws.

Prove the pass: for each cue, grab one frame just before and one just after it from the **exported file**, plot the waveform around it, then give a human the 5 riskiest timestamps to check with headphones (largest beat error, long sounds, the reveal). Do not claim the sound is good because the numbers pass; an agent cannot listen.

## 6. Real recordings or procedural?

- **Recorded and licensed first** (CC0 libraries such as the one pinned in [`vendor/barty-motion-graphics`](../../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md), or your own foley). Check each source's current licence for your use before export and keep a credits file. Mixkit-type licences forbid redistributing the raw files, so download them into your project and do not commit them.
- **Procedural** (numpy) is a legitimate offline fallback: shipped for LEGO, news-reel and data pieces with no libraries and no licence risk. Seed it so the mix is deterministic and label it honestly in the project notes ("synthetic recipe"), never as a recording. One analysed history piece had 76.5 percent of its 200 cues synthetic; they were kept and not relabelled.
- Tool for sounds aimed at a move: [`vendor/earshot`](../../../vendor/earshot/) (`earshot sfx render <design> -o file.wav --dur 0.8 --apex 0.32` renders a take whose peak lands on a chosen time).

## 7. Procedural recipes that were shipped

| Sound | Recipe |
| --- | --- |
| Whoosh | white noise, band-passed with a sweep (about 300 to 4000 Hz across 8 slices), `sin^2` envelope, 0.35 to 0.5 s, several staggered copies panned across |
| Impact / boom | sine at 52 Hz plus 50 Hz times `exp(-14 t)`, decay `exp(-3.2 t)`, plus low-passed noise (300 Hz) with decay `exp(-18 t)` |
| Thud | sine 90 Hz, decay `exp(-22 t)`, plus low-passed noise |
| Riser | band-passed noise sweeping 400 to 6000 Hz, gain rising as `x^2.5`, about 1.1 s, ends on the hit |
| Tick / click | 1.4 to 2.6 kHz sine plus high-passed noise, decay `exp(-60..160 t)`, 0.03 to 0.08 s |
| Paper | noise band-passed 1.5 to 7 kHz, decay `exp(-16 t)` |
| Pad bed | stacked sine partials with slight detune and a slow swell, low-passed, a few dB under the SFX |

Runnable example (deterministic; numpy and ffmpeg only). It renders a cue list with ducking under a stand-in voice and masters it:

```python
import wave, subprocess
import numpy as np

SR = 48000
rng = np.random.default_rng(7)  # fixed seed: the same cue list always renders the same mix

def env_exp(n, rate):
    return np.exp(-np.arange(n) / SR * rate)

def lowpass(x, fc):  # one-pole low-pass, enough for a recipe
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc; y[i] = acc
    return y

def whoosh(dur=0.45):
    n = int(dur * SR); x = rng.standard_normal(n)
    return (lowpass(x, 3500) - lowpass(x, 300)) * np.sin(np.pi * np.arange(n) / n) ** 2 * 1.2

def impact(f0=52):
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 + 50 * np.exp(-t * 14)) * t) * env_exp(n, 3.2)
            + lowpass(rng.standard_normal(n), 300) * env_exp(n, 18) * 0.5)

def tick(freq=2200):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) * 0.5 + rng.standard_normal(n) * 0.3) * env_exp(n, 60)

def riser(dur=1.1):  # place it so it ENDS on the hit
    n = int(dur * SR)
    return lowpass(rng.standard_normal(n), 5000) * np.linspace(0, 1, n) ** 2.5 * 0.6

RECIPES = {"whoosh": whoosh, "impact": impact, "tick": tick, "riser": riser}
GAIN_DB = {"whoosh": -16, "impact": -10, "tick": -22, "riser": -18}

def place(buf, x, t, db, ends_at=False):
    if ends_at: t -= len(x) / SR
    i = max(0, int(t * SR)); x = x[: max(0, len(buf) - i)]
    buf[i:i + len(x)] += x * 10 ** (db / 20)

def render(cues, voice, dur, duck_db=-10, out="mix_raw.wav"):
    n = int(dur * SR); sfx = np.zeros(n)
    for c in cues:  # {"t": seconds, "type": "whoosh", "offset_ms": -67}
        t = c["t"] + c.get("offset_ms", 0) / 1000
        place(sfx, RECIPES[c["type"]](), t, c.get("gain_db", GAIN_DB[c["type"]]), c["type"] == "riser")
    k = int(0.3 * SR)
    env = np.convolve(np.abs(voice), np.ones(k) / k, "same")
    duck = 1 - (1 - 10 ** (duck_db / 20)) * np.clip(env / 0.02, 0, 1)  # SFX drop 10 dB where the voice is active
    mix = voice + sfx * duck
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out

if __name__ == "__main__":
    dur = 6.0
    voice = np.zeros(int(dur * SR)); t = np.arange(int(2 * SR)) / SR
    voice[int(1 * SR): int(3 * SR)] = np.sin(2 * np.pi * 180 * t) * 0.3  # stand-in "voice"
    cues = [{"t": 1.0, "type": "whoosh", "offset_ms": -67}, {"t": 3.5, "type": "riser"},
            {"t": 3.5, "type": "impact"}, {"t": 4.2, "type": "tick"}]
    render(cues, voice, dur)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "mix_raw.wav",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "48000", "mix.wav"], check=True)
```

Tested with Python 3.12, numpy and ffmpeg 6.1: it runs in a few seconds and writes `mix.wav`. Its recipes are starting points; compare them with recorded sounds before shipping.

## 8. Sound review checklist

- Every visible action has a sound, or the silence is declared in the beat map.
- Whoosh under 10 percent of cues; no identical takes back to back.
- At least two real silences; at least two J-cuts or L-cuts.
- No SFX within 9 dB of the voice during speech; music ducked 8 to 12 dB under speech.
- Hits land on the picture's frame (measured offset in ms for each cut).
- Exported file at -14 LUFS (plus or minus 1), true peak at or below -1 dBTP, mono fold-down checked.
- A human listened to the five riskiest timestamps.
