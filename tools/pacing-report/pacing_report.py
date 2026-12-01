#!/usr/bin/env python3
"""Pacing report for a finished (or draft) short-form video.

Measures, from the encoded file only:
  1. shot lengths (ffmpeg scene detection): count, median, mean, shortest, longest, cuts per 10 s;
  2. stretches with NO visual change longer than --max-static seconds (a "visual change" is a
     detected cut OR a sampled frame that differs enough from the frame at the last change, so
     text pops, UI motion and camera moves count, a frozen frame does not);
  3. repeated punch-in zoom bumps (a sudden centre zoom of 1.05x-1.35x between two sampled frames
     with no cut). Slow Ken Burns drifts are ignored;
  4. optionally, the offset between the cuts in a planned beat map CSV and the nearest detected cut.

Needs: Python 3.10+, numpy, Pillow, ffmpeg on PATH (or --ffmpeg). No network, no hard-coded paths.

Examples:
  python pacing_report.py final.mp4
  python pacing_report.py final.mp4 --max-static 3 --max-shot 3 --json report.json --csv shots.csv
  python pacing_report.py final.mp4 --beats retention-beat-map.csv --strict

Exit code: 0 = no flags, 2 = at least one flag and --strict was given, 1 = tool error.
A clean report does not prove the edit is good: it only measures cadence and repeated bumps.
Read the frames and listen to the audio.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import subprocess
import sys

import numpy as np
from PIL import Image

DRIFT_SCALES = (1.01, 1.02, 1.03, 1.06, 1.10, 1.15, 1.20, 1.30)  # drift explanations tried before counting a change
SIDE = 96  # analysis frames are squashed to SIDE x SIDE grayscale (aspect does not matter for diffs)


def run_ffmpeg(ffmpeg, args, binary=False):
    cmd = [ffmpeg, "-hide_banner", "-nostdin"] + args
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout if binary else p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace"), p.returncode


def probe_duration(ffmpeg, path):
    _, err, _ = run_ffmpeg(ffmpeg, ["-i", path])
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", err)
    if not m:
        raise RuntimeError("could not read duration; is this a video file?\n" + err[-400:])
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def detect_cuts(ffmpeg, path, threshold):
    _, err, rc = run_ffmpeg(ffmpeg, ["-i", path, "-an", "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    if rc != 0:
        raise RuntimeError("ffmpeg scene detection failed:\n" + err[-600:])
    return sorted({round(float(t), 3) for t in re.findall(r"pts_time:(\d+(?:\.\d+)?)", err)})


def sample_frames(ffmpeg, path, fps):
    out, err, rc = run_ffmpeg(
        ffmpeg,
        ["-i", path, "-an", "-vf", f"fps={fps},scale={SIDE}:{SIDE}:flags=area,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
        binary=True,
    )
    if rc != 0:
        raise RuntimeError("ffmpeg frame sampling failed:\n" + err[-600:])
    n = len(out) // (SIDE * SIDE)
    return np.frombuffer(out[: n * SIDE * SIDE], dtype=np.uint8).reshape(n, SIDE, SIDE).astype(np.float32)


def centre_zoom(frame, s):
    """Return `frame` zoomed in by factor s around the centre, same size."""
    half = SIDE / (2 * s)
    c = SIDE / 2
    box = (c - half, c - half, c + half, c + half)
    im = Image.fromarray(frame.astype(np.uint8)).resize((SIDE, SIDE), Image.BILINEAR, box=box)
    return np.asarray(im, dtype=np.float32)


def find_visual_changes(frames, fps, cuts, change_thresh):
    """Times (s) where something visibly changed: every cut, plus any sampled frame whose mean abs
    difference from the frame at the previous change exceeds change_thresh (0-255 scale)."""
    events = list(cuts)
    ref = frames[0]
    last_cut_idx = 0
    cut_idx = sorted({int(round(c * fps)) for c in cuts})
    for i in range(1, len(frames)):
        if cut_idx and last_cut_idx < len(cut_idx) and i >= cut_idx[last_cut_idx]:
            while last_cut_idx < len(cut_idx) and i >= cut_idx[last_cut_idx]:
                last_cut_idx += 1
            ref = frames[i]
            continue
        d = float(np.abs(frames[i] - ref).mean())
        if d > change_thresh:
            # a slow centre zoom (Ken Burns drift) explains the difference: not a new visual idea
            if min(float(np.abs(centre_zoom(ref, s) - frames[i]).mean()) for s in DRIFT_SCALES) < 0.45 * d:
                continue
            events.append(round(i / fps, 3))
            ref = frames[i]
    return sorted(set(events))


def find_zoom_bumps(frames, fps, cuts, window_s, scales, min_gain):
    """Detect sudden centre zooms. Compare frame i with frame i+w (w ~ window_s). A zoom is reported
    when zooming frame i by some s in `scales` explains frame i+w clearly better than no zoom does."""
    w = max(1, int(round(window_s * fps)))
    cut_frames = {int(round(c * fps)) for c in cuts}
    hits = []
    for i in range(0, len(frames) - w):
        if any(i <= cf <= i + w + 1 for cf in cut_frames):
            continue
        a, b = frames[i], frames[i + w]
        d0 = float(np.abs(a - b).mean())
        if d0 < 4.0:  # nothing moved enough to be a bump
            continue
        best_s, best_d = 1.0, d0
        for s in scales:
            d = float(np.abs(centre_zoom(a, s) - b).mean())
            if d < best_d:
                best_s, best_d = s, d
        if best_s > 1.0 and best_d < d0 * (1.0 - min_gain):
            hits.append((i / fps, best_s))
    events = []  # merge detections on consecutive sampled frames into one bump
    last_t = None
    for t, s in hits:
        if events and last_t is not None and t - last_t <= 1.5 / fps:
            e = events[-1]
            e["t_end"] = t + window_s
            e["scale"] = max(e["scale"], s)
        else:
            events.append({"t": round(t, 2), "t_end": round(t + window_s, 2), "scale": s})
        last_t = t
    for e in events:
        e["t_end"] = round(e["t_end"], 2)
        e["scale"] = round(e["scale"], 2)
    return events


def read_beat_cuts(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            try:
                rows.append((float(r["t_start"]), r.get("beat_id", ""), r.get("cut_in_type") or r.get("cut_type", "")))
            except (KeyError, ValueError):
                continue
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--scene", type=float, default=0.30, help="ffmpeg scene-change threshold, 0-1 (default 0.30; lower finds softer cuts)")
    ap.add_argument("--max-static", type=float, default=3.0, help="flag a stretch with no visual change longer than this many seconds (default 3.0)")
    ap.add_argument("--max-shot", type=float, default=0.0, help="also flag shots longer than this (default: same as --max-static; 0 = same)")
    ap.add_argument("--change", type=float, default=6.0, help="mean abs pixel difference (0-255) that counts as a visual change inside a shot (default 6)")
    ap.add_argument("--fps", type=float, default=12.0, help="analysis sampling rate (default 12)")
    ap.add_argument("--max-bumps", type=int, default=2, help="flag the video when it has more than this many punch-in zoom bumps (default 2)")
    ap.add_argument("--bump-window", type=float, default=0.25, help="seconds between the two frames compared for a bump (default 0.25)")
    ap.add_argument("--beats", help="optional beat-map CSV (columns t_start, beat_id, cut_in_type) to compare planned cuts with detected cuts")
    ap.add_argument("--json", help="write the full report as JSON")
    ap.add_argument("--csv", help="write the shot list (start, end, length) as CSV")
    ap.add_argument("--strict", action="store_true", help="exit with code 2 when anything is flagged")
    a = ap.parse_args(argv)

    try:
        dur = probe_duration(a.ffmpeg, a.video)
        cuts = [c for c in detect_cuts(a.ffmpeg, a.video, a.scene) if 0.05 < c < dur - 0.05]
        frames = sample_frames(a.ffmpeg, a.video, a.fps)
    except (RuntimeError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if len(frames) < 3:
        print("error: video too short to analyse", file=sys.stderr)
        return 1

    bounds = [0.0] + cuts + [dur]
    shots = [(round(s, 3), round(e, 3), round(e - s, 3)) for s, e in zip(bounds, bounds[1:]) if e - s > 0]
    lengths = [x[2] for x in shots]
    max_shot = a.max_shot or a.max_static

    changes = find_visual_changes(frames, a.fps, cuts, a.change)
    pts = [0.0] + changes + [dur]
    static = [{"from": round(x, 2), "to": round(y, 2), "seconds": round(y - x, 2)} for x, y in zip(pts, pts[1:]) if y - x > a.max_static]
    long_shots = [{"start": s, "end": e, "seconds": l} for s, e, l in shots if l > max_shot]

    bumps = find_zoom_bumps(frames, a.fps, cuts, a.bump_window, [1.05, 1.08, 1.12, 1.18, 1.25, 1.35], 0.35)

    report = {
        "file": a.video,
        "duration_s": round(dur, 2),
        "settings": {"scene": a.scene, "max_static": a.max_static, "max_shot": max_shot, "change": a.change, "fps": a.fps},
        "cuts": {
            "count": len(cuts),
            "per_10s": round(len(cuts) / dur * 10, 2),
            "shots": len(shots),
            "median_shot_s": round(statistics.median(lengths), 2),
            "mean_shot_s": round(statistics.mean(lengths), 2),
            "shortest_s": round(min(lengths), 2),
            "longest_s": round(max(lengths), 2),
        },
        "visual_changes": {"count": len(changes), "per_10s": round(len(changes) / dur * 10, 2)},
        "static_stretches": static,
        "long_shots": long_shots,
        "zoom_bumps": {"count": len(bumps), "events": bumps},
        "flags": [],
    }
    first_change = changes[0] if changes else dur
    report["first_visual_change_s"] = round(first_change, 2)

    if static:
        report["flags"].append(f"{len(static)} stretch(es) with no visual change longer than {a.max_static:g} s")
    if long_shots and not static:
        report["flags"].append(f"{len(long_shots)} shot(s) longer than {max_shot:g} s (they may still change inside; check)")
    if len(bumps) > a.max_bumps:
        report["flags"].append(f"{len(bumps)} punch-in zoom bumps (limit {a.max_bumps}); replace most with a change of subject, scale or angle")
    if first_change > 1.5:
        report["flags"].append(f"first visual change at {first_change:.1f} s; the opening may be static")

    if a.beats:
        planned = read_beat_cuts(a.beats)
        cmp_rows = []
        for t, bid, ctype in planned:
            if t <= 0.05 or t >= dur - 0.05:
                continue
            nearest = min(cuts, key=lambda c: abs(c - t), default=None)
            off = None if nearest is None else round((nearest - t) * 1000)
            cmp_rows.append({"beat": bid, "planned_s": t, "nearest_cut_s": nearest, "offset_ms": off, "cut_type": ctype})
        report["beat_map_comparison"] = cmp_rows
        missed = [r for r in cmp_rows if r["offset_ms"] is None or abs(r["offset_ms"]) > 250]
        if missed:
            report["flags"].append(f"{len(missed)} planned beat(s) with no detected cut within 250 ms (soft transitions are not detected; check by eye)")

    # human-readable output
    c = report["cuts"]
    print(f"{a.video}  {report['duration_s']} s")
    print(f"  shots {c['shots']} | cuts {c['count']} ({c['per_10s']}/10 s) | median {c['median_shot_s']} s | mean {c['mean_shot_s']} s | shortest {c['shortest_s']} s | longest {c['longest_s']} s")
    print(f"  visual changes (cuts + in-shot changes): {report['visual_changes']['count']} ({report['visual_changes']['per_10s']}/10 s); first at {report['first_visual_change_s']} s")
    for s in static:
        print(f"  STATIC  {s['from']:>6.2f} -> {s['to']:<6.2f}  ({s['seconds']} s without a visual change)")
    for s in long_shots:
        print(f"  LONG    {s['start']:>6.2f} -> {s['end']:<6.2f}  ({s['seconds']} s shot)")
    for e in bumps:
        print(f"  BUMP    {e['t']:>6.2f} -> {e['t_end']:<6.2f}  (centre zoom ~{e['scale']}x without a cut)")
    if a.beats:
        for r in report["beat_map_comparison"]:
            print(f"  BEAT    {r['beat'] or '-':<6} planned {r['planned_s']:>6.2f}  nearest cut {r['nearest_cut_s']}  offset {r['offset_ms']} ms")
    print("FLAGS:" if report["flags"] else "No flags (cadence only; still review frames and audio).")
    for f in report["flags"]:
        print("  - " + f)

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["shot", "start_s", "end_s", "length_s"])
            for i, (s, e, l) in enumerate(shots, 1):
                w.writerow([i, s, e, l])
    return 2 if (a.strict and report["flags"]) else 0


if __name__ == "__main__":
    sys.exit(main())
