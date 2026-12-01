#!/usr/bin/env python3
"""Convert animation frame numbers into audio cue times, with an optional speed factor.

An animation keyed at 24 fps has frame f at t = (f - 1) / 24 seconds.  If the final
cut is sped up (for example voice and picture x1.15), divide the times by the factor.

    python frames_to_cues.py 61 121 170 --fps 24
    python frames_to_cues.py 61 121 170 --fps 24 --speed 1.15 --json
    python frames_to_cues.py --from-json cues_frames.json --fps 24 > cues_seconds.json
cues_frames.json looks like {"bridge_seat": [170], "steps": [20, 24, 28]}.
"""
from __future__ import annotations

import argparse
import json
import sys


def to_seconds(frame: float, fps: float, speed: float = 1.0) -> float:
    return round((frame - 1) / fps / speed, 4)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames", nargs="*", type=float)
    parser.add_argument("--fps", type=float, default=24.0)
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--from-json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.from_json:
        with open(args.from_json, encoding="utf-8") as handle:
            groups = json.load(handle)
        print(json.dumps({k: [to_seconds(f, args.fps, args.speed) for f in v] for k, v in groups.items()}, indent=1))
        return 0
    seconds = [to_seconds(f, args.fps, args.speed) for f in args.frames]
    print(json.dumps(seconds) if args.json else " ".join(f"{s:.3f}" for s in seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
