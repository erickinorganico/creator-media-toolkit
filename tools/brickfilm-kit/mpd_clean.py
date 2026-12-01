#!/usr/bin/env python3
"""Clean a multi-part LDraw model (.mpd/.ldr) so it can serve as a text-free background building.

Removes, and reports:
  * minifigure parts (heads, torsos, hips, legs, arms, hands, hair) and sub-models named like a figure;
  * sub-models whose name matches a pattern (default: sign, letter, marquee, sticker, banner, flag);
  * printed and sticker variants of parts (3069bp12.dat -> 3069b.dat): plain colour instead of baked text.
References to removed sub-models are removed from every file in the model.  Everything else is copied
unchanged, so licence and author header lines stay in the output (credit the authors in the video notes).

    python mpd_clean.py model.mpd model_clean.mpd
    python mpd_clean.py model.mpd model_clean.mpd --drop-model "tree" --keep-minifigs --report report.json

Stdlib only.  The result still has to be looked at: a shop name can also be built from tiles
(letters as separate bricks), which no filename pattern catches.
"""
import argparse
import json
import re
import sys
from collections import Counter

MINIFIG_PARTS = (r"3626\w*", r"973\w*", r"3815\w*", r"3816\w*", r"3817\w*", r"3818\w*", r"3819\w*", r"3820\w*",
                 r"970\w*", r"971\w*", r"972\w*", r"3841\w*", r"3274\w*", r"3901\w*", r"3626\w*", r"4485\w*",
                 r"30\d{3}p\w+", r"minifig\w*")
PRINTED = re.compile(r"^(\d+[a-z]?)p[a-z]{0,2}\d+[a-z0-9]*\.dat$", re.I)


def parse(path):
    """Return (preamble, [(name, [lines])]) for an MPD; a plain LDR becomes one block."""
    blocks, cur, name, pre = [], None, None, []
    for line in open(path, encoding="utf-8", errors="replace").read().splitlines():
        m = re.match(r"0\s+FILE\s+(.+)", line, re.I)
        if m:
            if cur is not None:
                blocks.append((name, cur))
            name, cur = m.group(1).strip(), [line]
        elif cur is None:
            pre.append(line)
        else:
            cur.append(line)
    if cur is not None:
        blocks.append((name, cur))
    if not blocks:
        blocks = [("main.ldr", pre)]
        pre = []
    return pre, blocks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--drop-model", default=r"sign|letter|marquee|sticker|banner|flag|minifig|figure",
                    help="regex (case-insensitive) of sub-model names to remove")
    ap.add_argument("--keep-minifigs", action="store_true", help="do not remove minifigure parts")
    ap.add_argument("--keep-prints", action="store_true", help="do not replace printed parts by plain ones")
    ap.add_argument("--report", help="write the report as JSON")
    a = ap.parse_args()

    pre, blocks = parse(a.input)
    drop_re = re.compile(a.drop_model, re.I)
    fig_re = re.compile(r"^(?:" + "|".join(MINIFIG_PARTS) + r")\.dat$", re.I)
    main_name = blocks[0][0]
    dropped = {n.lower() for n, _ in blocks[1:] if drop_re.search(n)}   # never drop the main model
    removed, reprinted = Counter(), Counter()
    out = list(pre)
    for name, lines in blocks:
        if name.lower() in dropped:
            removed[f"submodel:{name}"] += 1
            continue
        for line in lines:
            parts = line.split(None, 14)
            if len(parts) == 15 and parts[0] == "1":
                ref = parts[14].strip()
                if ref.lower() in dropped:
                    removed[f"ref:{ref}"] += 1
                    continue
                if not a.keep_minifigs and fig_re.match(ref):
                    removed[f"minifig-part:{ref}"] += 1
                    continue
                if not a.keep_prints and PRINTED.match(ref):
                    plain = PRINTED.sub(lambda m: m.group(1) + ".dat", ref)
                    reprinted[f"{ref}->{plain}"] += 1
                    line = " ".join(parts[:14]) + " " + plain
            out.append(line)
    with open(a.output, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    report = {"main": main_name, "removed": dict(removed), "reprinted": dict(reprinted),
              "submodels_kept": [n for n, _ in blocks if n.lower() not in dropped]}
    print(f"removed {sum(removed.values())} items, plain-ified {sum(reprinted.values())} printed parts; "
          f"{len(report['submodels_kept'])} files kept -> {a.output}")
    if a.report:
        json.dump(report, open(a.report, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
