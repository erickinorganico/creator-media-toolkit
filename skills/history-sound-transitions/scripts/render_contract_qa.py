#!/usr/bin/env python3
"""Technical contract of a code-built (Pillow) piece, checked on small samples BEFORE the full render.

Born from real defects: a mutable cache (a scene painted on a cached background corrupted later frames),
a flag with negative height and an inverted chair at p ~ 0, and nearly empty frames mid-transition.

Your module must expose  draw(t, with_captions) -> PIL.Image  and may expose
  SHOTS = [(t0, fn, kind, duration, cause), ...]   TD = {kind: transition_seconds}   DURATION   cap_words()
Checks (exit code 1 if any fails):
  property   painting on the frame returned by draw(t) does not change the next draw(t)   (cache must hand out copies)
  seek       same hash going forward, backward and interleaved                            (no hidden state between scenes)
  extremes   every transition at t0, t0+1 frame, midpoint, end-1 frame, end, end+1 frame: no exception and no almost-empty frame
             (share of flat tiles >= --empty; shots of kind 'pale' are exempt)
  shots      no shot longer than --max-shot seconds
  captions   no caption group with more than 3 words (needs cap_words() returning (t0, t1, [(word, ...), ...]))
  benchmark  seconds per frame cold and an estimate of the full render with --workers
A PASS covers only the listed samples. It does not certify aesthetics, acting or sound.

Usage:
  python render_contract_qa.py --project path/to/project --out evidence/qa-contract.json [--times 0.4,31.2,90] [--fps 12]
"""
import argparse
import hashlib
import importlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import ImageDraw


def frame_hash(im):
    return hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()[:16]


def flat_share(im, threshold):
    """Share of flat tiles (std < 4) in the lower area (below a top margin). Calibrated on real sheets:
    empty frames scored 0.71 to 0.95; normal shots 0.23 to 0.62."""
    g = np.asarray(im.convert("L").resize((135, 240)), "float32")[60:236]
    tiles = g.reshape(11, 16, 9, 15).transpose(0, 2, 1, 3).reshape(99, -1)
    share = float((tiles.std(1) < 4).mean())
    return share >= threshold, round(share, 2)


def main(a):
    root = Path(a.project).resolve()
    sys.path.insert(0, str(root))
    mod = importlib.import_module(a.module)
    fps = a.fps
    duration = getattr(mod, "DURATION", None)
    shots = list(getattr(mod, "SHOTS", []))
    td = getattr(mod, "TD", {})
    fail, rep = [], {}

    # benchmark + property
    t = float(a.t)
    c0 = time.perf_counter(); f = mod.draw(t, True); cold = time.perf_counter() - c0
    ref = frame_hash(f)
    ImageDraw.Draw(f).rectangle((0, 0, f.width, f.height), fill=(255, 0, 0))
    c0 = time.perf_counter(); g = mod.draw(t, True); warm = time.perf_counter() - c0
    rep["property"] = dict(t=t, same_after_painting=frame_hash(g) == ref)
    if frame_hash(g) != ref:
        fail.append(f"property: painting on draw({t}) changed the next draw -> the cache hands out the object, not a copy")

    # seek
    base = duration or 10
    times = [float(x) for x in a.times.split(",")] if a.times else [t, base * .5, base * .9]
    fwd = {x: frame_hash(mod.draw(x, True)) for x in times}
    bwd = {x: frame_hash(mod.draw(x, True)) for x in reversed(times)}
    mixed = {}
    for x in times:
        mod.draw(times[-1], True)
        mixed[x] = frame_hash(mod.draw(x, True))
    bad = [x for x in times if not (fwd[x] == bwd[x] == mixed[x])]
    rep["seek"] = dict(times=times, different=bad)
    if bad:
        fail.append(f"seek: result depends on visiting order at {bad}")

    # extremes of each transition
    extremes, durations = [], []
    sel = [(i, s) for i, s in enumerate(shots) if i and td.get(s[2], 0)]
    if a.max_shots:
        sel = sel[: a.max_shots]
    for i, s in sel:
        t0, d, fr = s[0], td[s[2]], 1 / fps
        for label, x in (("t0", t0), ("t0+1", t0 + fr), ("mid", t0 + d / 2), ("end-1", t0 + d - fr), ("end", t0 + d), ("end+1", t0 + d + fr)):
            try:
                c0 = time.perf_counter(); im = mod.draw(x, True); durations.append(time.perf_counter() - c0)
                empty, share = flat_share(im, a.empty)
                if empty and s[2] != "pale" and not (label == "t0" and shots[i - 1][2] == "pale"):
                    fail.append(f"shot {i} {s[2]} {label} t={x:.3f}: almost empty frame ({share:.0%} flat tiles)")
                extremes.append(dict(shot=i, kind=s[2], sample=label, t=round(x, 3), flat=share))
            except Exception as ex:  # report, do not crash the audit
                fail.append(f"shot {i} {s[2]} {label} t={x:.3f}: exception {type(ex).__name__}: {ex}")
    rep["extremes"] = extremes

    # shot lengths and captions
    if shots:
        starts = [s[0] for s in shots] + [duration or shots[-1][0]]
        long = [(i, round(b - a_, 2)) for i, (a_, b) in enumerate(zip(starts, starts[1:])) if b - a_ > a.max_shot]
        rep["long_shots"] = long
        for i, d in long:
            fail.append(f"shot {i} lasts {d}s > {a.max_shot}s: add a visual beat or a cut with a cause")
    if hasattr(mod, "cap_words"):
        big = [(round(x[0], 2), " ".join(w[0] for w in x[2])) for x in mod.cap_words() if len(x[2]) > 3]
        rep["long_captions"] = big
        for t_, txt in big:
            fail.append(f"caption at {t_}s has more than 3 words: '{txt}'")

    per = float(np.median(durations)) if durations else cold
    n = math.ceil((duration or 0) * fps)
    rep["benchmark"] = dict(cold_s=round(cold, 3), cached_s=round(warm, 4), median_s=round(per, 3), frames=n,
                            estimated_minutes=round(n * per / max(1, a.workers) / 60, 1), workers=a.workers,
                            note="transition frames draw two scenes, so this overestimates")
    rep["failures"], rep["pass"] = fail, not fail
    rep["source_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(root.glob("*.py"))}
    text = json.dumps(rep, indent=1)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("property", "seek", "benchmark", "failures", "pass")}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--module", default="scenes")
    ap.add_argument("--out")
    ap.add_argument("--t", type=float, default=0.4, help="time used for the property and benchmark checks")
    ap.add_argument("--times", help="comma-separated times for the seek check (default: 3 times of your own)")
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--max-shots", type=int, default=0, help="limit how many transitions are sampled (0 = all)")
    ap.add_argument("--max-shot", type=float, default=3.0, help="longest allowed shot in seconds")
    ap.add_argument("--empty", type=float, default=0.7, help="flat-tile share that counts as an empty frame")
    ap.add_argument("--workers", type=int, default=3)
    sys.exit(main(ap.parse_args()))
