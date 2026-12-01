"""Command line: python -m stickman_rig {init,render,qa,sheet} ..."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .scene import Scene, load_scene

DEMO = Path(__file__).resolve().parent.parent / "scenes" / "demo.json"


def cmd_init(a):
    dst = Path(a.out)
    if dst.exists() and not a.force:
        sys.exit(f"{dst} exists (use --force)")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DEMO, dst)
    print(f"wrote {dst}")


def cmd_render(a):
    sc = Scene(load_scene(a.scene))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fps = a.fps or sc.fps
    t0, t1 = a.start, a.end if a.end is not None else sc.dur
    n0, n1 = int(round(t0 * fps)), int(round(t1 * fps))
    for i in range(n0, n1):
        sc.render(i / fps, ss=a.supersample).save(out / f"f{i:05d}.png")
    print(f"{n1 - n0} frames -> {out}")
    if a.video:
        ff = shutil.which("ffmpeg")
        if not ff:
            sys.exit("ffmpeg not found; frames are written, encode them yourself")
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(n0),
                        "-i", str(out / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", a.video], check=True)
        print(f"video -> {a.video}")


def cmd_qa(a):
    sc = Scene(load_scene(a.scene))
    rep = sc.qa()
    text = json.dumps(rep, indent=1)
    if a.json:
        Path(a.json).write_text(text, encoding="utf-8")
    print(json.dumps(rep["stats"], indent=1))
    kinds = {}
    for i in rep["issues"]:
        kinds.setdefault(i["kind"], []).append(i)
    for k, v in kinds.items():
        print(f"{k}: {len(v)} (first at t={v[0]['t']}s)")
    if not rep["issues"]:
        print("no issues")
    sys.exit(1 if rep["issues"] else 0)


def cmd_sheet(a):
    sc = Scene(load_scene(a.scene))
    times = [float(x) for x in a.times.split(",")] if a.times else [i * sc.dur / (a.count - 1) for i in range(a.count)]
    sc.contact_sheet(times, cols=a.cols).save(a.out)
    print(f"sheet -> {a.out}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="stickman_rig", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="write a demo scene JSON you can edit")
    p.add_argument("out"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_init)
    p = sub.add_parser("render", help="export PNG frames (and optionally an MP4) from a scene")
    p.add_argument("scene"); p.add_argument("--out", required=True); p.add_argument("--fps", type=int)
    p.add_argument("--start", type=float, default=0.0); p.add_argument("--end", type=float)
    p.add_argument("--supersample", type=int, default=2, help="1 = fast and jagged, 2 = default, 3 = slow and clean")
    p.add_argument("--video", help="also encode this MP4 with ffmpeg (optional)"); p.set_defaults(fn=cmd_render)
    p = sub.add_parser("qa", help="measure hand/elbow jumps, elbow flips, reach, foot slide, freezes; exit 1 if any")
    p.add_argument("scene"); p.add_argument("--json", help="write the full report here"); p.set_defaults(fn=cmd_qa)
    p = sub.add_parser("sheet", help="contact sheet at chosen times")
    p.add_argument("scene"); p.add_argument("--out", required=True); p.add_argument("--times")
    p.add_argument("--count", type=int, default=12); p.add_argument("--cols", type=int, default=4); p.set_defaults(fn=cmd_sheet)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
