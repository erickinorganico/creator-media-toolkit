#!/usr/bin/env python3
"""Mix sound effects and music from a cue list into one loudness-normalised WAV.

Needs numpy and ffmpeg.  Sound files may be any format ffmpeg reads.  Paths in the cue
file are relative to the cue file; "sfx_dir" is where the effect names are looked up.

cues.json
{
  "duration": 20.0,
  "sfx_dir": "sfx",
  "music": "music.wav", "music_db": -2,
  "events": [
    {"t": 0.0,  "file": "room.ogg",  "db": -34, "loop": true, "fade_in": 0.4, "why": "room tone"},
    {"t": 7.04, "file": "impact.ogg","db": -3,  "max_s": 1.0, "why": "bridge seats"}
  ],
  "clicks": {"times": [7.0, 7.1], "files": ["click.ogg", "click2.ogg"], "db": 0,
             "pitch_var": 0.03, "db_var": 2, "max_s": 0.25, "seed": 11}
}

    python mix_cues.py cues.json final_mix.wav --lufs -14 --true-peak -2
The "clicks" block places one randomly chosen file per time (never the same file twice
in a row), with random pitch and level so that a build of 20 pieces does not sound like
one sample repeated.  Writes <output>.log.json with what was placed and the final
integrated loudness measured by ffmpeg.
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def repitch(x: np.ndarray, factor: float) -> np.ndarray:
    """Resample by linear interpolation: factor > 1 = higher and shorter."""
    n = int(len(x) / factor)
    idx = np.arange(n) * factor
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cues", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lufs", type=float, default=-14.0)
    parser.add_argument("--true-peak", type=float, default=-2.0)
    args = parser.parse_args()
    base = args.cues.parent
    cues = json.loads(args.cues.read_text(encoding="utf-8"))
    sfx_dir = base / cues.get("sfx_dir", ".")
    total = int(round(cues["duration"] * SR))
    mix = np.zeros((total, 2), np.float32)
    cache: dict[str, np.ndarray] = {}
    log = []

    def sound(name: str) -> np.ndarray:
        if name not in cache:
            cache[name] = load(sfx_dir / name)
        return cache[name]

    def place(x: np.ndarray, t: float, db: float, name: str, why: str) -> None:
        start = int(round(t * SR))
        if start < 0:
            x, start = x[-start:], 0
        x = x[: total - start] * 10 ** (db / 20)
        mix[start:start + len(x)] += x
        log.append({"t": round(t, 3), "file": name, "db": round(db, 1), "why": why})

    for event in cues.get("events", []):
        x = sound(event["file"])
        if event.get("pitch", 1.0) != 1.0:
            x = repitch(x, event["pitch"])
        if event.get("loop"):
            x = np.tile(x, (total // len(x) + 1, 1))[: total - int(round(event["t"] * SR))]
        if event.get("max_s"):
            x = x[: int(event["max_s"] * SR)]
        if event.get("fade_in"):
            k = min(len(x), int(event["fade_in"] * SR))
            x = x.copy()
            x[:k] *= np.linspace(0, 1, k)[:, None]
        place(x, event["t"], event["db"], event["file"], event.get("why", ""))
    clicks = cues.get("clicks")
    if clicks:
        rnd = random.Random(clicks.get("seed", 11))
        last = None
        for t in clicks["times"]:
            name = rnd.choice([f for f in clicks["files"] if f != last] or clicks["files"])
            last = name
            x = sound(name)[: int(clicks.get("max_s", 0.25) * SR)]
            x = repitch(x, 1 + rnd.uniform(-clicks.get("pitch_var", 0.03), clicks.get("pitch_var", 0.03)))
            place(x, t, clicks.get("db", 0) + rnd.uniform(-clicks.get("db_var", 2), clicks.get("db_var", 2)), name, "click")
    if cues.get("music"):
        music = load(base / cues["music"])[:total]
        mix[: len(music)] += music * 10 ** (cues.get("music_db", -2) / 20)
    tail = int(0.1 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None]

    raw = args.output.with_suffix(".raw.f32")
    mix.astype("<f4").tofile(raw)
    source = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]
    target = f"I={args.lufs}:TP={args.true_peak}:LRA=11"
    probe = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", *source, "-af", f"loudnorm={target}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rindex("{"): probe.rindex("}") + 1])
    norm = (f"loudnorm={target}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    ceiling = 10 ** (args.true_peak / 20)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *source, "-af", f"{norm},alimiter=limit={ceiling:.3f}:level=disabled,aresample={SR}",
                    "-ac", "2", "-c:a", "pcm_s16le", str(args.output)], check=True)
    raw.unlink()
    check = subprocess.run(["ffmpeg", "-nostats", "-i", str(args.output), "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    summary = [line.strip() for line in check.splitlines() if line.strip().startswith(("I:", "Peak:"))][-2:]
    args.output.with_suffix(".log.json").write_text(json.dumps({"placed": log, "measured": summary}, indent=1), encoding="utf-8")
    print(f"{args.output} {' | '.join(summary)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
