#!/usr/bin/env python3
"""Audio receipt for a finished episode MP4, measured on the exported file.

Decodes the MP4's audio (needs ffmpeg on PATH) and compares it with the stems you
mixed from:
  * correlation   : Pearson correlation between the MP4 audio and (voice + rest);
                    gain-insensitive, so loudness normalization does not matter. Default pass >= 0.99
  * offset        : lag of the best cross-correlation, in milliseconds. Default pass: 0 (+-1 sample window)
  * voice margin  : median level of the voice minus the level of the rest (music + effects) over
                    frames where the voice is active. Default pass >= 18 dB
  * loudness      : integrated LUFS and true peak from ffmpeg's ebur128
It also reports duration. It cannot judge whether the sound is good: a human still listens.

Needs numpy. Stems must be PCM WAV (convert with ffmpeg first).
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

RATE = 16000


def decode(path, tmp):
    out = Path(tmp) / (Path(path).stem + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "1",
                    "-ar", str(RATE), "-c:a", "pcm_s16le", str(out)], check=True)
    with wave.open(str(out), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768.0


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    text = r.stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", text)
    peak = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", text)
    return (float(lufs[-1]) if lufs else None), (float(peak[-1]) if peak else None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mp4", type=Path)
    ap.add_argument("--voice", type=Path, required=True, help="voice-only WAV, as mixed")
    ap.add_argument("--rest", type=Path, required=True, help="music + effects WAV, as mixed")
    ap.add_argument("--min-corr", type=float, default=0.99)
    ap.add_argument("--min-margin-db", type=float, default=18.0)
    ap.add_argument("--max-offset-ms", type=float, default=1.0)
    ap.add_argument("--json", type=Path, help="write the receipt here")
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        final = decode(a.mp4, tmp)
        voice = decode(a.voice, tmp)
        rest = decode(a.rest, tmp)
    n = min(len(final), len(voice), len(rest))
    expected = voice[:n] + rest[:n]
    f = final[:n]
    corr = float(np.corrcoef(f, expected)[0, 1]) if n > 1 else 0.0
    # offset by FFT cross-correlation on the first 60 s
    m = min(n, RATE * 60)
    size = 1 << int(np.ceil(np.log2(2 * m)))
    xc = np.fft.irfft(np.fft.rfft(f[:m], size) * np.conj(np.fft.rfft(expected[:m], size)), size)
    lag = int(np.argmax(np.concatenate([xc[-(m - 1):], xc[:m]]))) - (m - 1)
    offset_ms = lag * 1000.0 / RATE
    hop = int(RATE * 0.05)
    k = n // hop
    v = np.sqrt((voice[:k * hop].reshape(k, hop) ** 2).mean(axis=1) + 1e-12)
    r = np.sqrt((rest[:k * hop].reshape(k, hop) ** 2).mean(axis=1) + 1e-12)
    active = 20 * np.log10(v) > -40
    margin = float(np.median(20 * np.log10(v[active]) - 20 * np.log10(r[active]))) if active.any() else None
    lufs, peak = loudness(a.mp4)
    checks = {
        "correlation": {"value": round(corr, 4), "pass": corr >= a.min_corr},
        "offset_ms": {"value": round(offset_ms, 3), "pass": abs(offset_ms) <= a.max_offset_ms},
        "voice_margin_db": {"value": None if margin is None else round(margin, 1),
                            "pass": margin is not None and margin >= a.min_margin_db},
        "integrated_lufs": {"value": lufs, "note": "report only; target about -16 LUFS"},
        "true_peak_dbfs": {"value": peak, "note": "report only; keep clear of 0 dBFS"},
        "duration_s": {"value": round(n / RATE, 2)}}
    ok = all(c["pass"] for c in checks.values() if "pass" in c)
    receipt = {"checks": checks, "result": "PASS (measured; human listening still required)" if ok else "FAIL"}
    text = json.dumps(receipt, indent=2)
    print(text)
    if a.json:
        a.json.write_text(text, encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
