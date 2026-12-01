#!/usr/bin/env python3
"""Audit a shot table against a timeline: coverage, cadence, cuts near the voice.

A portable stand-in for the "per-frame audit" step of a 2D episode engine. It
checks the TABLE (timing and variety); it cannot see pixels. Framing, clipping
and off-frame checks still need stills or a render (see the edu-episode-direct
skill).

shots.csv columns (header required):
  id,t0,t1,kind,scale[,camera][,speaker][,note]
  kind   : free text such as single, reverse, table, detail, crayon, punch, enter
  scale  : a number, bigger = closer (1.0 wide ... 2.0 tight)
timeline.json: the file written by build_timeline.py (lines with start/end).

Exit code 1 if any FAIL. WARN rows are judgement calls, not rules.
"""
import argparse
import csv
import json
import sys
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shots", type=Path, help="shots.csv")
    ap.add_argument("timeline", type=Path, help="timeline.json")
    ap.add_argument("--max-shot", type=float, default=4.0,
                    help="WARN if one shot lasts longer than this many seconds (default 4.0)")
    ap.add_argument("--min-shot", type=float, default=0.5,
                    help="WARN if a shot is shorter than this (default 0.5)")
    ap.add_argument("--cut-lead", type=float, nargs=2, default=(0.25, 0.03),
                    metavar=("BEFORE", "AFTER"),
                    help="a line 'has a cut' if a shot starts within BEFORE seconds before "
                         "or AFTER seconds after its start (default 0.25 0.03)")
    ap.add_argument("--same-scale-limit", type=float, default=3.0,
                    help="WARN if consecutive shots keep the same kind+scale for longer than "
                         "this many seconds (default 3.0)")
    ap.add_argument("--tolerance", type=float, default=0.02,
                    help="gap/overlap tolerance in seconds (default 0.02)")
    a = ap.parse_args(argv)

    tl = json.loads(a.timeline.read_text(encoding="utf-8-sig"))
    with a.shots.open(newline="", encoding="utf-8-sig") as f:
        shots = [{**r, "t0": float(r["t0"]), "t1": float(r["t1"]),
                  "scale": float(r.get("scale") or 1.0)} for r in csv.DictReader(f)]
    shots.sort(key=lambda s: s["t0"])
    rows, fails = [], 0

    def add(level, what):
        nonlocal fails
        rows.append((level, what))
        fails += level == "FAIL"

    total = tl["total_duration"]
    if not shots:
        raise SystemExit("no shots in table")
    if abs(shots[0]["t0"]) > a.tolerance:
        add("FAIL", f"first shot starts at {shots[0]['t0']}s, not 0")
    if abs(shots[-1]["t1"] - total) > a.tolerance:
        add("FAIL", f"last shot ends at {shots[-1]['t1']}s, timeline is {total}s")
    for s, nxt in zip(shots, shots[1:]):
        gap = nxt["t0"] - s["t1"]
        if abs(gap) > a.tolerance:
            add("FAIL", f"{'gap' if gap > 0 else 'overlap'} of {abs(gap):.2f}s between "
                        f"{s['id']} and {nxt['id']}")
    for s in shots:
        d = s["t1"] - s["t0"]
        if d <= 0:
            add("FAIL", f"shot {s['id']} has non-positive length")
        elif d > a.max_shot:
            add("WARN", f"shot {s['id']} lasts {d:.1f}s (> {a.max_shot}s): reframe, push in, "
                        "or cut to a reaction")
        elif d < a.min_shot:
            add("WARN", f"shot {s['id']} lasts {d:.2f}s (< {a.min_shot}s): readable on a phone?")
    run_start = 0
    for i in range(1, len(shots) + 1):
        same = (i < len(shots) and shots[i]["kind"] == shots[run_start]["kind"]
                and abs(shots[i]["scale"] - shots[run_start]["scale"]) < 1e-6)
        if not same:
            span = shots[i - 1]["t1"] - shots[run_start]["t0"]
            if i - run_start > 1 and span > a.same_scale_limit:
                add("WARN", f"shots {shots[run_start]['id']}..{shots[i-1]['id']} keep the same "
                            f"kind and scale for {span:.1f}s: change scale or perspective")
            run_start = i
    starts = [s["t0"] for s in shots]
    before, after = a.cut_lead
    for line in tl["lines"]:
        if line.get("silent"):
            continue
        if not any(line["start"] - before <= t <= line["start"] + after for t in starts):
            add("WARN", f"line {line['id']} (starts {line['start']}s) has no cut within "
                        f"{before}s before / {after}s after its start")
    punch = [s for s in shots if s["kind"].lower() in ("punch", "punchline", "zoom")]
    add("INFO", f"{len(shots)} shots, mean length {total / len(shots):.2f}s, "
                f"{len(punch)} punch shot(s), kinds: "
                f"{', '.join(sorted({s['kind'] for s in shots}))}")
    if not any(s["kind"].lower().startswith("reverse") for s in shots):
        add("INFO", "no reverse shot in this table (fine for a one-location demo; "
                    "usually wanted in a dialogue scene)")
    for level, what in rows:
        print(f"{level:4} {what}")
    print("RESULT:", "FAIL" if fails else "PASS (table only; still check pixels)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
