#!/usr/bin/env python3
"""Audit the relationship between cuts and sound in a code-built (Python/Pillow) piece.

Your project module must expose
    SHOTS = [(t0, fn, kind, duration, cause), ...]
        t0       start time in seconds (derive it from word timings, never typed by hand)
        fn       the drawing function of the shot (its __name__ is used in messages)
        kind     transition INTO the shot: 'cut', 'pale' or a material kind such as 'tear', 'page', 'push', 'ink', 'bars'
        duration seconds the shot lasts
        cause    one line explaining why this cut exists
and you pass the mixer's cue list as JSON:
    {"cues": [{"t": 12.4, "src": "paper-tear"}, ...],
     "music": {"sections": [{"start": 0, "end": 9.5, "gain_db": -22}, ...]}}

It FAILS (exit code 1) when:
  - a shot has no written cause;
  - a material transition has no cue of its material within +-0.15 s;
  - whoosh cues are more than 10 % of all cues;
  - there is a gap longer than --gap seconds with no cue and no cut, outside declared music silences;
  - there is no music section at -40 dB or lower (no silence for a punchline).
Two consecutive shots with the same non-cut transition kind are reported as notes.

Usage:
  python audit_cut_sound.py --project path/to/project --mix evidence/mix.json --out evidence/audit.json
  python audit_cut_sound.py --help
"""
import argparse
import importlib
import json
import sys
from pathlib import Path

DEFAULT_MATERIAL = {
    "tear": ["paper-tear"],
    "page": ["paper-swish"],
    "push": ["paper-swish"],
    "bars": ["mallet", "hit"],
    "ink": ["pencil", "__silence__"],
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="folder that contains the scenes module")
    ap.add_argument("--module", default="scenes", help="module name that defines SHOTS (default: scenes)")
    ap.add_argument("--mix", required=True, help="mixer cue list JSON")
    ap.add_argument("--out", help="write the JSON report here")
    ap.add_argument("--gap", type=float, default=3.0, help="longest allowed gap without a cue or cut (default 3.0 s)")
    ap.add_argument("--tolerance", type=float, default=0.15, help="seconds between a transition and its material cue (default 0.15)")
    ap.add_argument("--material-map", help="JSON file {kind: [accepted cue sources]} replacing the defaults")
    ap.add_argument("--max-whoosh", type=float, default=0.10, help="largest allowed share of whoosh cues (default 0.10)")
    a = ap.parse_args(argv)

    sys.path.insert(0, str(Path(a.project).resolve()))
    scenes = importlib.import_module(a.module)
    mix = json.loads(Path(a.mix).read_text(encoding="utf-8"))
    cues = mix["cues"]
    sections = mix.get("music", {}).get("sections", [])
    material = DEFAULT_MATERIAL
    if a.material_map:
        material = json.loads(Path(a.material_map).read_text(encoding="utf-8"))

    fail, notes = [], []
    shots = list(scenes.SHOTS)
    for i, (t0, fn, kind, dur, cause) in enumerate(shots):
        name = getattr(fn, "__name__", str(fn))
        if not str(cause).strip():
            fail.append(f"shot {i} ({name}): no cause written")
        if kind in material:
            near = {c["src"] for c in cues if abs(c["t"] - t0) <= a.tolerance}
            accepted = set(material[kind])
            if not (near & accepted) and "__silence__" not in accepted:
                fail.append(f"shot {i} ({name}) {kind} @{t0:.2f}s: no cue from {sorted(accepted)} within {a.tolerance}s (found {sorted(near) or 'nothing'})")
        if i and kind not in ("cut", "pale") and shots[i - 1][2] == kind:
            notes.append(f"shots {i - 1},{i}: transition '{kind}' repeated")

    whoosh_share = sum(c["src"] == "whoosh" for c in cues) / max(1, len(cues))
    if whoosh_share > a.max_whoosh:
        fail.append(f"whoosh is {whoosh_share:.0%} of cues (limit {a.max_whoosh:.0%})")

    silences = [(s["start"], s["end"]) for s in sections if s.get("gain_db", 0) <= -40]
    events = sorted([c["t"] for c in cues] + [s[0] for s in shots])
    gaps = []
    for x, y in zip(events, events[1:]):
        if y - x > a.gap and not any(s <= x + 0.5 and e >= y - 0.5 for s, e in silences):
            gaps.append((round(y - x, 2), round(x, 2)))
    for g, t in gaps:
        fail.append(f"gap of {g}s with no cue or cut starting at {t}s (a gap is usually a missing visual beat as well as missing sound)")
    if not silences:
        fail.append("no music section at -40 dB or lower: there is no silence for a punchline")

    report = dict(shots=len(shots), cues=len(cues), whoosh_pct=round(whoosh_share * 100, 1), silences=silences, failures=fail, notes=notes)
    text = json.dumps(report, indent=1)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
