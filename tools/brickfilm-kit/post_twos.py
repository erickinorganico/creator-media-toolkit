#!/usr/bin/env python3
"""Turn a rendered image sequence (animation on twos) into a graded, letterboxed MP4.

Pipeline (the order matters): frames -> fps=24 -> optional scale -> vignette -> fine grain
-> pad to 16:9 with bars -> fade in/out -> H.264 (+ audio).

Frames rendered on twos are only the odd numbers (1,3,5...).  They are read with the
concat demuxer using the duration of each file (1/12 s), which works with any numbering
and on every platform (no -pattern_type glob needed).

    python post_twos.py renders/shot01 out.mp4 --audio mix.wav --seq-fps 12
    python post_twos.py renders/shot01 out.mp4 --width 1920 --height 1080 --grain 4 --no-fade
Requires ffmpeg and ffprobe on PATH and Pillow.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

NUMBER = re.compile(r"(\d+)\.(png|jpg|jpeg)$", re.I)


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--seq-fps", type=float, default=12.0, help="rate of the rendered sequence: 12 for twos at 24 fps, 24 for ones")
    parser.add_argument("--fps", type=int, default=24, help="delivery frame rate")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080, help="canvas height; a 2.39:1 picture is padded with bars")
    parser.add_argument("--grain", type=int, default=4, help="noise strength, 0 to disable (2-4 is subtle)")
    parser.add_argument("--no-vignette", action="store_true")
    parser.add_argument("--no-fade", action="store_true")
    parser.add_argument("--fade-in", type=float, default=0.4)
    parser.add_argument("--fade-out", type=float, default=0.5)
    parser.add_argument("--bitrate", default="13M")
    args = parser.parse_args()

    files = sorted((p for p in args.frames.iterdir() if NUMBER.search(p.name)), key=lambda p: int(NUMBER.search(p.name).group(1)))
    if not files:
        print("no frames found", file=sys.stderr)
        return 1
    duration = len(files) / args.seq_fps
    width, height = Image.open(files[0]).size
    filters = [f"fps={args.fps}"]
    if width != args.width:
        height = round(height * args.width / width / 2) * 2
        filters.append(f"scale={args.width}:{height}:flags=lanczos")
    if not args.no_vignette:
        filters.append("vignette=angle=PI/5:mode=forward")
    if args.grain:
        filters.append(f"noise=alls={args.grain}:allf=t")
    filters.append(f"pad={args.width}:{args.height}:0:{(args.height - height) // 2}:black")
    if not args.no_fade:
        filters += [f"fade=t=in:st=0:d={args.fade_in}", f"fade=t=out:st={duration - args.fade_out:.3f}:d={args.fade_out}"]
    filters.append("format=yuv420p")
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "frames.txt"
        step = 1.0 / args.seq_fps
        lines = []
        for path in files:
            lines.append(f"file '{path.resolve().as_posix()}'\nduration {step:.6f}")
        lines.append(f"file '{files[-1].resolve().as_posix()}'")  # concat quirk: repeat the last file
        listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
        command = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
        if args.audio:
            command += ["-i", str(args.audio)]
        command += ["-vf", ",".join(filters), "-t", f"{duration:.3f}", "-r", str(args.fps)]
        if args.audio:
            command += ["-c:a", "aac", "-b:a", "256k", "-map", "0:v", "-map", "1:a"]
        command += ["-c:v", "libx264", "-b:v", args.bitrate, "-preset", "slow", "-tune", "grain" if args.grain else "film",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(args.output)]
        run(command)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(args.output)],
                           capture_output=True, text=True, check=True).stdout.strip()
    print(f"{args.output}: {float(probe):.2f}s (expected {duration:.2f}s from {len(files)} frames at {args.seq_fps} fps)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
