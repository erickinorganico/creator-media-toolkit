#!/usr/bin/env python3
"""Compare motion metrics over hand-picked gesture windows (before vs after a fix).

This is a descriptive measurement, not an approval of the animation. It reports,
per window: sampled steps, automatic cel/atlas switches, P95 and max displacement
per step, P95 speed, and the number of fast vertical reversals (the visual
"vibration" signature). Pick windows that exclude deliberate cuts and deliberate
intention changes, and compare windows with the same cadence and the same scale.

Input JSON:
  {"windows": [{"id": "nod-line-03",
                "samples": [{"t": 0.000, "x": 540, "y": 1210, "cel": "F:0"},
                            {"t": 0.033, "x": 541, "y": 1208, "cel": "F:0"}]}]}
x/y are pixels of a registered anchor (neck root, chin pivot, ear root), t is in
seconds, "cel" is optional (the drawing/atlas cell shown on that frame).
"""
import argparse
import json
import math
import sys
from pathlib import Path


def p95(values):
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * 0.95) - 1)]


def report(data, min_reversal_px=2.0):
    """Return per-window metrics for a dict shaped like the input JSON."""
    results = []
    for window in data["windows"]:
        samples = window["samples"]
        displacement, speed, vertical = [], [], []
        switches = 0
        for a, b in zip(samples, samples[1:]):
            dt = b["t"] - a["t"]
            if dt <= 0:
                raise ValueError(f"window {window.get('id', '?')}: times must increase")
            dx, dy = b["x"] - a["x"], b["y"] - a["y"]
            dist = math.hypot(dx, dy)
            if not (math.isfinite(dist) and math.isfinite(dt)):
                raise ValueError(f"window {window.get('id', '?')}: non-finite value")
            displacement.append(dist)
            speed.append(dist / dt)
            vertical.append(dy)
            if "cel" in a and "cel" in b and a["cel"] != b["cel"]:
                switches += 1
        reversals = sum(
            1 for u, v in zip(vertical, vertical[1:])
            if u * v < 0 and abs(u) >= min_reversal_px and abs(v) >= min_reversal_px)
        results.append({
            "id": window.get("id", ""),
            "steps": len(displacement),
            "cel_switches": switches,
            "p95_displacement_px": round(p95(displacement), 3),
            "max_displacement_px": round(max(displacement, default=0.0), 3),
            "p95_speed_px_s": round(p95(speed), 3),
            "y_reversals_above_threshold": reversals,
        })
    return {
        "windows": results,
        "reversal_threshold_px_per_step": min_reversal_px,
        "scope": ("Selected windows without deliberate cuts or intention changes. "
                  "Compare the same cadence and scale. Not an aesthetic approval."),
    }


def compare(before, after):
    """Side-by-side table for windows with the same id."""
    index = {w["id"]: w for w in after["windows"]}
    lines = ["window | cel switches | P95 px/step | max px/step | fast Y reversals",
             "--- | --- | --- | --- | ---"]
    for w in before["windows"]:
        o = index.get(w["id"])
        if o is None:
            continue
        lines.append(" | ".join([
            w["id"],
            f'{w["cel_switches"]} -> {o["cel_switches"]}',
            f'{w["p95_displacement_px"]} -> {o["p95_displacement_px"]}',
            f'{w["max_displacement_px"]} -> {o["max_displacement_px"]}',
            f'{w["y_reversals_above_threshold"]} -> {o["y_reversals_above_threshold"]}']))
    return "\n".join(lines)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="JSON with gesture windows (see above)")
    ap.add_argument("--baseline", type=Path,
                    help="JSON of the same windows measured before the fix; prints a before -> after table")
    ap.add_argument("--output", type=Path, help="write the JSON report here instead of stdout")
    ap.add_argument("--min-reversal-px", type=float, default=2.0,
                    help="per-step vertical move that counts toward a reversal (descriptive, "
                         "not a universal limit; depends on scale and cadence). Default 2")
    args = ap.parse_args(argv)
    if args.min_reversal_px < 0:
        ap.error("--min-reversal-px cannot be negative")
    after = report(load(args.input), args.min_reversal_px)
    text = json.dumps(after, indent=2)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    elif not args.baseline:
        print(text)
    if args.baseline:
        before = report(load(args.baseline), args.min_reversal_px)
        print(compare(before, after))
    return 0


if __name__ == "__main__":
    sys.exit(main())
