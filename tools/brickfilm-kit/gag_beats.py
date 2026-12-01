#!/usr/bin/env python3
"""Check the timing of a brickfilm gag written as a beat sheet.

Beat sheet JSON (frames at 24 fps, animation on twos, so every start should be an odd frame):

{"name": "plate seats", "speed": 1.0, "fps": 24, "twos": true,
 "setup":        {"start": 201, "frames": 24},
 "escalation":   {"start": 225, "frames": 80},
 "anticipation": {"start": 305, "frames": 8},
 "action":       {"start": 313, "frames": 4},
 "hold":         {"start": 317, "frames": 20},
 "cut_after":    5}

Rules checked (defaults from a production that worked; change them with the flags):
  setup 24-48 frames, anticipation 6-8 frames, action 2-4 frames, hold 12-24 frames (+2-4 when the cut is sped up),
  cut 4-6 frames after the climax, no part over 4 s, beats contiguous, starts on odd frames for twos.
Prints the beat table in frames and seconds (the seconds are the final cut after "speed") and exits 1
when a rule fails.  The numbers are craft defaults, not laws: override them when the gag needs it.

    python gag_beats.py gag.json
    python gag_beats.py gag.json --hold 8-30
"""
import argparse
import json
import sys

ORDER = ["setup", "escalation", "anticipation", "action", "hold"]
OPTIONAL = {"escalation"}


def span(text):
    a, b = text.split("-")
    return int(a), int(b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("beats", help="beat sheet JSON")
    ap.add_argument("--setup", default="24-48", help="allowed frames, MIN-MAX")
    ap.add_argument("--anticipation", default="6-8")
    ap.add_argument("--action", default="2-4")
    ap.add_argument("--hold", default="12-24")
    ap.add_argument("--cut-after", default="4-6")
    a = ap.parse_args()

    g = json.load(open(a.beats, encoding="utf-8"))
    fps, speed, twos = g.get("fps", 24), g.get("speed", 1.0), g.get("twos", True)
    limits = {"setup": span(a.setup), "anticipation": span(a.anticipation), "action": span(a.action), "hold": span(a.hold)}
    if speed > 1.0:                                   # a faster cut eats holds: give them a few frames back
        lo, hi = limits["hold"]
        limits["hold"] = (lo + 2, hi + 4)
    problems, rows, prev_end = [], [], None
    for name in ORDER:
        b = g.get(name)
        if not b:
            if name in limits and name not in OPTIONAL:
                problems.append(f"missing beat: {name}")
            continue
        start, n = int(b["start"]), int(b["frames"])
        end = start + n
        if twos and start % 2 == 0:
            problems.append(f"{name}: starts on even frame {start}; on twos poses live on odd frames")
        if prev_end is not None and start != prev_end:
            problems.append(f"{name}: starts at {start} but the previous beat ends at {prev_end}")
        if name in limits and not limits[name][0] <= n <= limits[name][1]:
            problems.append(f"{name}: {n} frames, expected {limits[name][0]}-{limits[name][1]}")
        if n / fps > 4:
            problems.append(f"{name}: longer than 4 s ({n / fps:.1f} s)")
        rows.append((name, start, end, n))
        prev_end = end
    cut = g.get("cut_after")
    lo, hi = span(a.cut_after)
    if cut is None:
        problems.append("missing cut_after (frames between the climax and the cut)")
    elif not lo <= int(cut) <= hi:
        problems.append(f"cut_after: {cut} frames, expected {lo}-{hi}")
    print(f"gag: {g.get('name', '?')}   speed x{speed}")
    for name, s, e, n in rows:
        print(f"  {name:13s} frames {s:4d}-{e:4d}  ({n:3d} f = {n / fps / speed:5.2f} s in the cut)")
    total = sum(r[3] for r in rows)
    print(f"  total {total} f = {total / fps / speed:.2f} s in the cut")
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
