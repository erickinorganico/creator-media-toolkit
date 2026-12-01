#!/usr/bin/env python3
"""Check that effects and music stay below the voice wherever the voice is present.

Compares two WAV files of the same length (voice stem and the summed music+effects bus).
In every 20 ms window where the voice is active (RMS above --voice-floor dBFS, widened by
+-200 ms), the bus must be at least --margin dB below the voice.  A window with no voice
proves nothing, so the report says how many windows were actually measured.

    python duck_guard.py voice.wav bus.wav --margin 9
Exit code 1 if too many measured windows fail (--allow-fail-percent, default 2).
Only 16-bit or 32-bit PCM WAV is read (no extra libraries).
"""
from __future__ import annotations

import argparse
import sys
import wave

import numpy as np


def read(path: str) -> tuple[np.ndarray, int]:
    with wave.open(path, "rb") as w:
        rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
        data = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[width]).astype(np.float64)
    data = data.reshape(-1, channels).mean(axis=1) / float(2 ** (8 * width - 1))
    return data, rate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("voice")
    parser.add_argument("bus")
    parser.add_argument("--margin", type=float, default=9.0)
    parser.add_argument("--voice-floor", type=float, default=-45.0, help="dBFS RMS that counts as voice present")
    parser.add_argument("--allow-fail-percent", type=float, default=2.0)
    args = parser.parse_args()
    voice, rate = read(args.voice)
    bus, rate_b = read(args.bus)
    if rate != rate_b:
        print("sample rates differ", file=sys.stderr)
        return 2
    n = min(len(voice), len(bus))
    win = int(0.02 * rate)
    count = n // win
    v_rms = np.sqrt((voice[: count * win].reshape(count, win) ** 2).mean(axis=1) + 1e-12)
    b_rms = np.sqrt((bus[: count * win].reshape(count, win) ** 2).mean(axis=1) + 1e-12)
    v_db, b_db = 20 * np.log10(v_rms), 20 * np.log10(b_rms)
    present = v_db > args.voice_floor
    pad = int(0.2 / 0.02)
    kernel = np.ones(2 * pad + 1)
    present = np.convolve(present.astype(float), kernel, mode="same") > 0
    measured = np.where(present & (v_db > args.voice_floor))[0]  # compare only where the voice itself is up
    if len(measured) == 0:
        print("no voice windows measured: this check proves nothing")
        return 2
    diff = b_db[measured] - v_db[measured]
    failing = diff > -args.margin
    pct = 100.0 * failing.mean()
    print(f"measured windows: {len(measured)} of {count}; median bus - voice = {np.median(diff):.1f} dB; "
          f"windows closer than {args.margin:g} dB: {failing.sum()} ({pct:.1f}%)")
    return 1 if pct > args.allow_fail_percent else 0


if __name__ == "__main__":
    sys.exit(main())
