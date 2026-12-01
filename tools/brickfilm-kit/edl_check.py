#!/usr/bin/env python3
"""Validate an edit decision list (EDL) for a multi-camera brickfilm cut.

EDL JSON (times in seconds):
{
  "duration": 24.0,
  "fps": 24,
  "segments": [
    {"t0": 0.0, "t1": 1.6, "clip": "shot01_main", "from": 0.42, "note": "setup"},
    {"t0": 1.6, "t1": 3.2, "clip": "shot01_close", "from": 1.2, "lips": true}
  ],
  "blacks": [[10.0, 10.2]]
}
"from" is the source time inside the clip where the segment starts.

Source clips are described in an inventory JSON (optional but recommended):
{"shot01_main": {"first": 1, "last": 240, "fps": 24, "step": 2}}
With it the checker verifies that every segment stays inside rendered frames (handles).

    python edl_check.py edl.json --inventory inventory.json --min-shot 0.8 --max-shot 4
Exit code 1 when any error is found; warnings do not change the exit code.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("edl", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--min-shot", type=float, default=0.5, help="shorter segments are warnings (seconds)")
    parser.add_argument("--max-shot", type=float, default=4.0, help="longer segments need lips/gag/hold flag, else warning")
    parser.add_argument("--tolerance", type=float, default=1e-3, help="gap/overlap tolerance in seconds")
    args = parser.parse_args()

    edl = json.loads(args.edl.read_text(encoding="utf-8"))
    inventory = json.loads(args.inventory.read_text(encoding="utf-8")) if args.inventory else {}
    segments = edl["segments"]
    fps = edl.get("fps", 24)
    errors, warnings = [], []
    previous_end = 0.0
    previous_clip = None
    for index, seg in enumerate(segments):
        label = f"#{index} {seg.get('clip')}@{seg.get('t0')}"
        length = seg["t1"] - seg["t0"]
        if length <= 0:
            errors.append(f"{label}: t1 <= t0")
        if index == 0 and abs(seg["t0"]) > args.tolerance:
            errors.append(f"{label}: the cut does not start at 0")
        gap = seg["t0"] - previous_end
        if abs(gap) > args.tolerance and not any(b[0] - args.tolerance <= previous_end and b[1] + args.tolerance >= seg["t0"]
                                                   for b in edl.get("blacks", [])):
            (errors if gap < 0 else warnings).append(f"{label}: {'overlap' if gap < 0 else 'gap'} of {gap:+.3f}s with the previous segment")
        previous_end = seg["t1"]
        if length < args.min_shot:
            warnings.append(f"{label}: very short ({length:.2f}s)")
        if length > args.max_shot and not (seg.get("lips") or seg.get("gag") or seg.get("hold")):
            warnings.append(f"{label}: {length:.2f}s with no lips/gag/hold flag (will feel slow)")
        if seg.get("clip") == previous_clip and seg.get("clip") is not None:
            warnings.append(f"{label}: same clip twice in a row (a jump cut, not a camera change)")
        previous_clip = seg.get("clip")
        info = inventory.get(seg.get("clip"))
        if info:
            first_t = (info["first"] - 1) / info.get("fps", fps)
            last_t = (info["last"] - 1) / info.get("fps", fps)
            start = seg.get("from", 0.0)
            if start < first_t - args.tolerance or start + length > last_t + 1.0 / info.get("fps", fps) + args.tolerance:
                errors.append(f"{label}: source range {start:.2f}-{start + length:.2f}s is outside rendered frames "
                              f"{info['first']}-{info['last']} ({first_t:.2f}-{last_t:.2f}s)")
        elif inventory:
            errors.append(f"{label}: clip not in the inventory")
    if abs(previous_end - edl.get("duration", previous_end)) > args.tolerance:
        errors.append(f"last segment ends at {previous_end:.3f}s but duration says {edl['duration']}")
    lengths = [s["t1"] - s["t0"] for s in segments]
    summary = {"segments": len(segments), "median_s": round(statistics.median(lengths), 2),
               "mean_s": round(statistics.mean(lengths), 2), "shortest_s": round(min(lengths), 2),
               "longest_s": round(max(lengths), 2), "errors": len(errors), "warnings": len(warnings)}
    print(json.dumps(summary))
    for line in errors:
        print("ERROR  ", line)
    for line in warnings:
        print("warning", line)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
