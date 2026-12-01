#!/usr/bin/env python3
"""Contact sheet of an image sequence, with the frame number printed on each tile.

Use it for look-dev review (5-12 key frames) and for the final "did every shot
render?" check (every Nth frame of the whole sequence).

    python contact_sheet.py renders/shot01 sheet.jpg --cols 6 --width 320 --every 6
    python contact_sheet.py renders/shot01 sheet.jpg --frames 1,61,121,181,239
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NUMBER = re.compile(r"(\d+)(?=\.[A-Za-z0-9]+$)")


def frame_number(path: Path) -> int:
    match = NUMBER.search(path.name)
    return int(match.group(1)) if match else -1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="folder with frames named like f_0001.png / frame.0001.jpg")
    parser.add_argument("output", type=Path, help="output image (.jpg or .png)")
    parser.add_argument("--cols", type=int, default=6)
    parser.add_argument("--width", type=int, default=320, help="tile width in pixels")
    parser.add_argument("--every", type=int, default=1, help="take every Nth file of the sequence")
    parser.add_argument("--frames", help="comma list of frame numbers instead of --every (nearest existing frame is used)")
    args = parser.parse_args()

    files = sorted((p for p in args.folder.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".exr"}),
                   key=frame_number)
    if not files:
        print(f"no images in {args.folder}", file=sys.stderr)
        return 1
    if args.frames:
        wanted = [int(v) for v in args.frames.split(",")]
        numbers = [frame_number(p) for p in files]
        chosen = [files[min(range(len(files)), key=lambda i: abs(numbers[i] - w))] for w in wanted]
    else:
        chosen = files[:: max(1, args.every)]
    first = Image.open(chosen[0]).convert("RGB")
    height = round(first.height * args.width / first.width)
    rows = (len(chosen) + args.cols - 1) // args.cols
    sheet = Image.new("RGB", (args.width * args.cols, height * rows), "black")
    font = ImageFont.load_default(size=16)
    for index, path in enumerate(chosen):
        tile = Image.open(path).convert("RGB").resize((args.width, height), Image.LANCZOS)
        x, y = (index % args.cols) * args.width, (index // args.cols) * height
        sheet.paste(tile, (x, y))
        draw = ImageDraw.Draw(sheet)
        label = str(frame_number(path))
        draw.rectangle((x, y, x + 8 * len(label) + 10, y + 20), fill="black")
        draw.text((x + 4, y + 1), label, fill=(255, 220, 0), font=font)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, quality=88)
    print(f"{args.output}: {len(chosen)} tiles, {sheet.width}x{sheet.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
