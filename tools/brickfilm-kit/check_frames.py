#!/usr/bin/env python3
"""Check a rendered image sequence before encoding it.

Looks for: missing frame numbers, zero-byte or unreadable files, mixed sizes or
modes, near-black frames (a frame that never rendered), and leftover ".part" files.
Exit code 0 = clean, 1 = problems found.

    # animation on twos: frames 1,3,5,...,239 must all exist
    python check_frames.py renders/shot01 --first 1 --last 240 --step 2 --size 1920x804

    # also write a JSON report next to the frames
    python check_frames.py renders/shot01 --first 1 --last 240 --step 2 --report qa/shot01.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageStat

NUMBER = re.compile(r"(\d+)\.(png|jpg|jpeg|exr|tif|tiff)$", re.I)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--first", type=int, required=True)
    parser.add_argument("--last", type=int, required=True)
    parser.add_argument("--step", type=int, default=1, help="2 for an animation on twos (only odd frames rendered)")
    parser.add_argument("--size", help="expected WIDTHxHEIGHT")
    parser.add_argument("--black", type=float, default=2.0, help="mean luma below this (0-255) counts as black (default 2)")
    parser.add_argument("--report", type=Path, help="write the findings as JSON")
    args = parser.parse_args()

    found: dict[int, Path] = {}
    partial = []
    for path in args.folder.iterdir():
        if path.name.endswith(".part") or ".part." in path.name:
            partial.append(path.name)
        match = NUMBER.search(path.name)
        if match:
            found[int(match.group(1))] = path
    expected = list(range(args.first, args.last + 1, args.step))
    missing = [n for n in expected if n not in found]
    extra = sorted(n for n in found if n not in set(expected) and args.first <= n <= args.last)
    empty, unreadable, black, sizes = [], [], [], {}
    for number in expected:
        path = found.get(number)
        if path is None:
            continue
        if path.stat().st_size == 0:
            empty.append(number)
            continue
        try:
            with Image.open(path) as image:
                image.load()
                sizes.setdefault(f"{image.width}x{image.height} {image.mode}", []).append(number)
                if ImageStat.Stat(image.convert("L")).mean[0] < args.black:
                    black.append(number)
        except Exception:
            unreadable.append(number)
    wrong_size = []
    if args.size:
        wrong_size = [n for key, nums in sizes.items() if key.split()[0] != args.size for n in nums]
    problems = {"missing": missing, "empty": empty, "unreadable": unreadable, "near_black": black,
                "wrong_size": wrong_size, "partial_files": partial, "mixed_sizes_or_modes": list(sizes) if len(sizes) > 1 else []}
    problems = {key: value for key, value in problems.items() if value}
    report = {"folder": str(args.folder), "expected": len(expected), "present": len(expected) - len(missing),
              "sizes": {k: len(v) for k, v in sizes.items()}, "unexpected_extra_numbers": extra, "problems": problems}
    print(json.dumps(report, indent=1))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
