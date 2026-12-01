#!/usr/bin/env python3
"""Place sound-effect files on a stereo track from a cue sheet (one cue per action).

cues.csv (header required):  effect,t,gain_db,pan
  effect   : file name (without .wav) inside --sfx-dir, e.g. whoosh
  t        : seconds on the episode timeline where the PEAK of the sound should land
  gain_db  : level of the effect, e.g. -12
  pan      : -1 (left) .. 0 (centre) .. 1 (right)

Peak alignment: each effect is shifted so its loudest sample (searched in its
first --peak-window seconds) lands exactly on t, i.e. on the contact frame. Use
--no-peak-align to start the file at t instead.

Optional ducking: with --voice voice.wav the effects are lowered by --duck-db
wherever the voice is active (50 ms RMS above --voice-threshold-db, smoothed).
The voice is never edited or mixed into the output.

Needs numpy. Reads PCM WAV (8/16/24/32-bit int) only; convert OGG/MP3 first:
  ffmpeg -i whoosh.ogg -ar 48000 whoosh.wav
Writes --output (stereo 16-bit WAV) and <output>.cues.json with the final times.
Measure loudness and peaks on the exported MP4, not on this file.
"""
import argparse
import csv
import json
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 48000


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        n, ch, width, rate = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if width == 2:
        data = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
    elif width == 1:
        data = (np.frombuffer(raw, np.uint8).astype(np.float32) - 128.0) / 128.0
    elif width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        data = v.astype(np.float32) / (1 << 23)
    elif width == 4:
        data = np.frombuffer(raw, "<i4").astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"{path}: unsupported sample width {width}")
    data = data.reshape(-1, ch).mean(axis=1)
    if rate != RATE:                                   # simple linear resample
        x = np.linspace(0, len(data) - 1, int(len(data) * RATE / rate))
        data = np.interp(x, np.arange(len(data)), data).astype(np.float32)
    return data


def voice_gate(voice, total, threshold_db, duck_db):
    """Per-sample gain (1 or -duck_db) following the voice activity."""
    hop = int(RATE * 0.05)
    frames = len(voice) // hop
    gain = np.ones(total, dtype=np.float32)
    if frames == 0:
        return gain
    rms = np.sqrt((voice[: frames * hop].reshape(frames, hop) ** 2).mean(axis=1) + 1e-12)
    active = 20 * np.log10(rms) > threshold_db
    # smooth: hold 150 ms after speech, ramp over 60 ms
    held = active.copy()
    for i in np.where(active)[0]:
        held[i:i + 3] = True
    target = np.where(held, 10 ** (-duck_db / 20), 1.0)
    per_sample = np.repeat(target, hop)[:total]
    kernel = np.ones(int(RATE * 0.06)) / int(RATE * 0.06)
    per_sample = np.convolve(per_sample, kernel, mode="same")
    gain[: len(per_sample)] = per_sample.astype(np.float32)
    return gain


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues", type=Path, help="cues.csv")
    ap.add_argument("--sfx-dir", type=Path, required=True, help="folder of effect WAV files")
    ap.add_argument("--duration", type=float, required=True, help="episode length in seconds")
    ap.add_argument("--output", type=Path, default=Path("sfx_mix.wav"))
    ap.add_argument("--voice", type=Path, help="voice track WAV, used only to duck the effects")
    ap.add_argument("--duck-db", type=float, default=3.0,
                    help="how much to lower effects under speech (default 3 dB)")
    ap.add_argument("--voice-threshold-db", type=float, default=-45.0,
                    help="RMS level that counts as speech (default -45 dBFS)")
    ap.add_argument("--no-peak-align", action="store_true")
    ap.add_argument("--peak-window", type=float, default=0.5,
                    help="seconds searched for the peak (default 0.5)")
    a = ap.parse_args(argv)

    total = int(a.duration * RATE)
    left, right = np.zeros(total, np.float32), np.zeros(total, np.float32)
    report = []
    with a.cues.open(newline="", encoding="utf-8-sig") as f:
        cues = list(csv.DictReader(f))
    cache = {}
    for i, cue in enumerate(cues):
        name = cue["effect"]
        if name not in cache:
            path = a.sfx_dir / f"{name}.wav"
            if not path.exists():
                raise SystemExit(f"cue {i}: missing effect file {path}")
            cache[name] = read_wav(path)
        fx = cache[name]
        t = float(cue["t"])
        offset = 0
        if not a.no_peak_align:
            window = fx[: max(1, int(a.peak_window * RATE))]
            offset = int(np.argmax(np.abs(window)))
        start = int(t * RATE) - offset
        gain = 10 ** (float(cue.get("gain_db") or 0) / 20)
        pan = max(-1.0, min(1.0, float(cue.get("pan") or 0)))
        lg, rg = np.sqrt((1 - pan) / 2) * gain, np.sqrt((1 + pan) / 2) * gain
        s0, s1 = max(0, start), min(total, start + len(fx))
        if s1 <= s0:
            report.append({"i": i, "effect": name, "t": t, "skipped": "outside the timeline"})
            continue
        seg = fx[s0 - start: s1 - start]
        left[s0:s1] += seg * lg
        right[s0:s1] += seg * rg
        report.append({"i": i, "effect": name, "t_peak": t, "file_start": round(start / RATE, 4),
                       "gain_db": float(cue.get("gain_db") or 0), "pan": pan})
    if a.voice:
        gate = voice_gate(read_wav(a.voice), total, a.voice_threshold_db, a.duck_db)
        left *= gate
        right *= gate
    peak = float(max(np.abs(left).max(), np.abs(right).max(), 1e-9))
    if peak > 0.98:
        left, right = left * 0.98 / peak, right * 0.98 / peak
        print(f"WARN sum clipped at {peak:.2f}; scaled to 0.98. Lower some gain_db values.")
    pcm = (np.stack([left, right], axis=1) * 32767).astype("<i2")
    with wave.open(str(a.output), "wb") as w:
        w.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())
    Path(str(a.output) + ".cues.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"{a.output}: {len(report)} cues placed, {a.duration}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
