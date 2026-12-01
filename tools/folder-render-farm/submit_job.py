#!/usr/bin/env python3
"""Submit a render job to a farm folder in the safe order.

1. copy the .blend (and any extra files) into jobs/<id>/
2. read them back and compute SHA-256
3. write jobs/<id>.json LAST and atomically, with the hashes inside

The watcher refuses to render when the hash of the .blend on the render machine
differs from the hash in the job, which catches stale or half-synced files.

Examples
--------
Render the odd frames of an animation on twos at final quality:
    python submit_job.py farm/ scene.blend --id shot01_v1 --frames 1-240 --step 2 --samples 100 --res 1920x804

Cheap look-dev of five frames, reviewed first, at 50 % size:
    python submit_job.py farm/ scene.blend --id a_look_shot01 --frames 1,61,121,181,239 --samples 48 --percent 50

Run any command (the watcher substitutes {job} and {farm}):
    python submit_job.py farm/ --id z_encode --command ffmpeg -y -framerate 12 -i jobs/shot01_v1/frames/f_%04d.png out.mp4
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("farm", type=Path, help="farm folder (the one that contains jobs/)")
    parser.add_argument("blend", nargs="?", type=Path, help=".blend file to render (omit with --command)")
    parser.add_argument("--id", required=True, help="job id; it sets the file names and the queue order (alphabetical)")
    parser.add_argument("--frames", help='"1-240" or "1,61,121" (a list keeps its order)')
    parser.add_argument("--step", type=int, default=1, help="frame step for a range; 2 = odd frames of an animation on twos")
    parser.add_argument("--samples", type=int)
    parser.add_argument("--res", help="WIDTHxHEIGHT, for example 1920x804")
    parser.add_argument("--percent", type=int, help="resolution percentage, 12-50 for cheap tests")
    parser.add_argument("--engine", help="CYCLES or an EEVEE engine name; default: what the .blend uses")
    parser.add_argument("--format", default="PNG", choices=["PNG", "JPEG", "OPEN_EXR"])
    parser.add_argument("--script", type=Path, help="python file copied next to the job and run inside the .blend first")
    parser.add_argument("--extra", type=Path, action="append", default=[], help="extra file to copy into jobs/<id>/ and hash")
    parser.add_argument("--expect-outputs", type=int, help="mark the job failed if fewer output files exist at the end")
    parser.add_argument("--command", nargs=argparse.REMAINDER, help="run a command instead of Blender")
    args = parser.parse_args()

    if "." in args.id or "/" in args.id or "\\" in args.id:
        parser.error("--id must not contain dots or slashes (one dot marks a pending job)")
    jobs = args.farm / "jobs"
    folder = jobs / args.id
    folder.mkdir(parents=True, exist_ok=True)
    job: dict = {"id": args.id}
    hashes: dict[str, str] = {}

    if args.command:
        job.update(kind="command", command=args.command)
    else:
        if not args.blend:
            parser.error("give a .blend or use --command")
        target = folder / "scene.blend"
        shutil.copyfile(args.blend, target)
        hashes["scene.blend"] = sha256(target)
        job.update(kind="blender", blend=f"jobs/{args.id}/scene.blend", sha256=hashes["scene.blend"],
                   out=f"jobs/{args.id}/frames", format=args.format)
        if args.frames:
            job["frames"] = args.frames
        if args.step != 1:
            job["step"] = args.step
        for key in ("samples", "percent", "engine"):
            if getattr(args, key):
                job[key] = getattr(args, key)
        if args.res:
            width, height = (int(v) for v in args.res.lower().split("x"))
            job["res"] = [width, height]
        if args.script:
            target_script = folder / args.script.name
            shutil.copyfile(args.script, target_script)
            hashes[args.script.name] = sha256(target_script)
            job["script"] = f"jobs/{args.id}/{args.script.name}"
    for extra in args.extra:
        target_extra = folder / extra.name
        shutil.copyfile(extra, target_extra)
        hashes[extra.name] = sha256(target_extra)
    if hashes:
        job["files_sha256"] = hashes
        (folder / "manifest.json").write_text(json.dumps(hashes, indent=1), encoding="utf-8")
    if args.expect_outputs:
        job["expect_outputs"] = args.expect_outputs

    pending = jobs / f"{args.id}.json"
    tmp = jobs / f"{args.id}.json.tmp"
    tmp.write_text(json.dumps(job, indent=1), encoding="utf-8")
    os.replace(tmp, pending)  # the farm only sees a complete job
    print(f"submitted {pending}")
    for name, digest in hashes.items():
        print(f"  {name}  {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
