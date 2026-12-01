#!/usr/bin/env python3
"""One ffmpeg finishing pass over a whole assembled video: highlight glow, 1 px chromatic fringe (6 px bursts
on emphasised words), a 4-frame flash on section starts, grain and vignette. Optionally muxes a mix.

Only needs ffmpeg on PATH (filters used: lutrgb, gblur, blend, rgbashift, eq, noise, vignette).

  python finishing_pass.py in.mp4 out.mp4 --emph 3.2 7.9 --hard 0 12.4 20.1 [--audio mix.wav]
  python finishing_pass.py in.mp4 out.mp4 --dry-run        # print the command only

--emph: times (s) of emphasised words      -> 0.1 s of 6 px red/blue split
--hard: times (s) of section starts         -> same split + a flash decaying from 0.16 over 4 frames
Grain inflates the file: the encode is capped with -maxrate 10000k (use 5500k for 1080x1920 at 24 fps social delivery).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys


def build(a) -> list[str]:
    hits = sorted(set(a.emph + a.hard))
    enable = "+".join(f"between(t,{h:.3f},{h + 0.1:.3f})" for h in hits) or "0"
    flash = "+".join(f"between(t,{h:.3f},{h + 4 / a.fps:.3f})*{a.flash}*(1-(t-{h:.3f})/{4 / a.fps:.3f})" for h in a.hard) or "0"
    fc = (
        "[0:v]format=gbrp,split[a][b];"
        "[b]lutrgb=r='max(0,val-175)*3.2':g='max(0,val-175)*3.2':b='max(0,val-175)*3.2',gblur=sigma=26[g];"
        f"[a][g]blend=all_mode=screen:all_opacity={a.glow},"
        "rgbashift=rh=-1:bh=1,"
        f"rgbashift=rh=-6:bh=6:enable='{enable}',"
        f"format=yuv420p,eq=eval=frame:brightness='{flash}',"
        f"noise=alls={a.grain}:allf=t,vignette=angle=PI/11[v]"
    )
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.src]
    if a.audio:
        cmd += ["-i", a.audio]
        fc += ";[1:a]alimiter=limit=0.7:level=disabled:attack=2:release=60[au]"  # peaks stay under about -3 dBFS
    cmd += ["-filter_complex", fc, "-map", "[v]"]
    cmd += ["-map", "[au]", "-c:a", "aac", "-b:a", "192k"] if a.audio else ["-map", "0:a?", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-maxrate", a.maxrate, "-bufsize", "20000k",
            "-pix_fmt", "yuv420p", "-r", str(a.fps), "-movflags", "+faststart", a.dst]
    return cmd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--emph", type=float, nargs="*", default=[])
    ap.add_argument("--hard", type=float, nargs="*", default=[])
    ap.add_argument("--audio")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--glow", type=float, default=0.22)
    ap.add_argument("--flash", type=float, default=0.16)
    ap.add_argument("--grain", type=int, default=7)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--maxrate", default="10000k")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cmd = build(a)
    if a.dry_run:
        print(" ".join(f'"{c}"' if " " in c or "'" in c else c for c in cmd))
        return
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")
    subprocess.run(cmd, check=True)
    print("wrote", a.dst, "- inspect a frame on a flash and on a bright title: the glow must not wash the text")


if __name__ == "__main__":
    main()
