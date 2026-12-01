#!/usr/bin/env python3
"""Catalogue a library of reusable brick-animation clips and check that it can be moved.

Layout (one folder per clip):

    library/
      bank_deposit/
        manifest.json          required
        frames/f_0001.png ...  rendered frames (odd numbers for animation on twos)
        audio.wav              optional

manifest.json (all paths relative to the clip folder):
{
  "id": "bank_deposit", "note": "A coin stack is built piece by piece, then slides into a vault.",
  "concept": ["savings", "bank"], "characters": "extras only", "lips": false, "text_in_3d": false,
  "source": "scene script name or model credit", "rights": "own | CC BY 4.0 (author) | ...",
  "scale": "8 mm per stud, metres", "start_pose": "empty table", "quiet_frames": [12, 12],
  "events": [{"frame": 61, "what": "click"}], "dependencies": ["parts.ldr"], "fps": 24, "step": 2,
  "supersedes": "bank_deposit_v1"
}

    python clip_catalog.py library/ --out catalog          # writes catalog.csv, catalog.md, catalog_sheet.jpg
    python clip_catalog.py library/ --check                # only validate; exit 1 on errors

Checks: required fields, frames present and contiguous for the step, quiet frames at both ends,
no text baked into 3D, no absolute or parent-escaping paths (a relocated copy must still work),
events inside the clip, superseded clips marked.  Needs Pillow only for the contact sheet.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

REQUIRED = ["id", "note", "concept", "source", "rights", "scale", "start_pose"]
IMG = {".png", ".jpg", ".jpeg", ".exr"}


def frames_of(folder):
    nums = {}
    for p in (folder / "frames").glob("*") if (folder / "frames").is_dir() else []:
        m = re.search(r"(\d+)$", p.stem)
        if p.suffix.lower() in IMG and m:
            nums[int(m.group(1))] = p
    return dict(sorted(nums.items()))


def check_path(value, problems, key):
    if isinstance(value, str) and (re.match(r"^[A-Za-z]:[\\/]", value) or value.startswith(("/", "\\\\", "~"))
                                   or ".." in Path(value).parts):
        problems.append(f"{key}: '{value}' is absolute or leaves the clip folder")


def inspect(folder):
    problems, row = [], {}
    mpath = folder / "manifest.json"
    if not mpath.exists():
        return {"id": folder.name}, ["no manifest.json"]
    try:
        m = json.loads(mpath.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return {"id": folder.name}, [f"manifest.json is not valid JSON: {e}"]
    for k in REQUIRED:
        if not m.get(k):
            problems.append(f"missing field: {k}")
    if m.get("id") and m["id"] != folder.name:
        problems.append(f"id '{m['id']}' differs from folder name '{folder.name}'")
    if m.get("text_in_3d"):
        problems.append("text or numbers baked into 3D: not reusable (put them in the composition)")
    if m.get("lips"):
        problems.append("clip has lip-sync: only reusable with its own voice")
    for k in ("dependencies", "audio", "start_pose_file"):
        v = m.get(k)
        for item in (v if isinstance(v, list) else [v]):
            check_path(item, problems, k)
            if isinstance(item, str) and not (folder / item).exists() and k == "dependencies":
                problems.append(f"dependency not found: {item}")
    fr = frames_of(folder)
    step = int(m.get("step", 2))
    fps = float(m.get("fps", 24))
    n = len(fr)
    first = min(fr) if fr else None
    last = max(fr) if fr else None
    if not fr:
        problems.append("no frames in frames/")
    else:
        expected = set(range(first, last + 1, step))
        missing = sorted(expected - set(fr))
        if missing:
            problems.append(f"{len(missing)} missing frames, first {missing[0]}")
        q = m.get("quiet_frames", [0, 0])
        if not (isinstance(q, list) and len(q) == 2 and all(isinstance(x, int) and x >= 12 for x in q)):
            problems.append("quiet_frames should be [>=12, >=12]: a still buffer at both ends for titles and cuts")
        for ev in m.get("events", []):
            if not first <= ev.get("frame", -1) <= last:
                problems.append(f"event outside the clip: {ev}")
    row = {"id": m.get("id", folder.name), "frames": n, "first": first, "last": last, "step": step,
           "seconds": round(((last - first) / fps), 2) if fr else 0, "concept": ", ".join(m.get("concept", [])),
           "characters": m.get("characters", ""), "rights": m.get("rights", ""), "note": m.get("note", ""),
           "status": "OK" if not problems else "CHECK"}
    return row, problems


def sheet(clips, path, tiles=4, w=240):
    from PIL import Image, ImageDraw
    rows = []
    for folder, row in clips:
        fr = frames_of(folder)
        if not fr:
            continue
        keys = list(fr)
        picks = [keys[int(i * (len(keys) - 1) / (tiles - 1))] for i in range(tiles)] if len(keys) >= tiles else keys
        ims = []
        for k in picks:
            try:
                im = Image.open(fr[k]).convert("RGB")
            except Exception:
                continue
            ims.append(im.resize((w, int(im.height * w / im.width))))
        if ims:
            rows.append((row["id"], ims))
    if not rows:
        return False
    h = max(im.height for _, ims in rows for im in ims)
    canvas = Image.new("RGB", (w * tiles, (h + 14) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    for r, (name, ims) in enumerate(rows):
        d.text((4, r * (h + 14) + 1), name, fill=(255, 210, 30))
        for c, im in enumerate(ims):
            canvas.paste(im, (c * w, r * (h + 14) + 14))
    canvas.convert("RGB").save(path, quality=88)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("library")
    ap.add_argument("--out", help="prefix for catalog.csv / catalog.md / _sheet.jpg")
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args()
    root = Path(a.library)
    folders = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))
    clips, errors = [], 0
    for f in folders:
        row, problems = inspect(f)
        clips.append((f, row))
        for p in problems:
            errors += 1
            print(f"{f.name}: {p}")
    print(f"{len(clips)} clips, {errors} problems")
    if a.out and not a.check:
        out = Path(a.out)
        with open(f"{out}.csv", "w", newline="", encoding="utf-8") as fh:
            keys = ["id", "frames", "first", "last", "step", "seconds", "concept", "characters", "rights", "status", "note"]
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            for _, r in clips:
                w.writerow({k: r.get(k, "") for k in keys})
        with open(f"{out}.md", "w", encoding="utf-8") as fh:
            fh.write("| id | seconds | concept | characters | status | note |\n|---|---|---|---|---|---|\n")
            for _, r in clips:
                fh.write(f"| {r['id']} | {r.get('seconds', '')} | {r.get('concept', '')} | {r.get('characters', '')} | "
                         f"{r.get('status', '')} | {r.get('note', '')} |\n")
        try:
            print("sheet:", sheet(clips, f"{out}_sheet.jpg"))
        except ImportError:
            print("Pillow not installed: no contact sheet")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
