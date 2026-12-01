#!/usr/bin/env python3
"""Put big text BEHIND the subject of a frame, choosing the size and place that stay legible.

You need the frame and a subject mask (white = subject, black = background; render it with the subject
in emission on a black world, or cut it out any other way).  The script tries font sizes from large to
small and positions on a grid, covers the text with the mask, and keeps the first candidate where

    hidden = share of the text's pixels covered by the subject      <= --max-hidden (default 0.14)
    hidden >= --min-hidden  so that the "behind" effect is visible   (default 0.06)

preferring places close to the subject's head (top of the mask).  Pass several masks (frames of the same
event) with --extra-masks to test against their union, which is what keeps the text readable during motion.

    python text_behind.py frame.png mask.png "PRICE" out.png --font Montserrat-Black.ttf
    python text_behind.py frame.png mask.png "PRICE" out.png --extra-masks m2.png m3.png --report r.json

Needs Pillow and numpy.
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_mask(path, size):
    m = Image.open(path).convert("L").resize(size)
    return np.asarray(m, dtype=np.float32) / 255.0


def fits(text, font_path, px, size, xy, margin=0.03):
    """True when the whole text box stays inside the frame with a margin."""
    font = ImageFont.truetype(font_path, px)
    l, t, r, b = font.getbbox(text, anchor="mm")
    W, H = size
    return (xy[0] + l >= margin * W and xy[0] + r <= (1 - margin) * W
            and xy[1] + t >= margin * H and xy[1] + b <= (1 - margin) * H)


def text_alpha(text, font_path, px, size, xy):
    font = ImageFont.truetype(font_path, px)
    layer = Image.new("L", size, 0)
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=font, fill=255, anchor="mm")
    return np.asarray(layer, dtype=np.float32) / 255.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frame")
    ap.add_argument("mask")
    ap.add_argument("text")
    ap.add_argument("output")
    ap.add_argument("--font", required=True, help="path to a .ttf/.otf (a heavy sans reads best)")
    ap.add_argument("--extra-masks", nargs="*", default=[], help="more masks of the same event (union is used)")
    ap.add_argument("--max-hidden", type=float, default=0.14)
    ap.add_argument("--min-hidden", type=float, default=0.06)
    ap.add_argument("--sizes", default="0.30,0.24,0.19,0.15,0.12,0.09", help="font heights as fractions of frame height")
    ap.add_argument("--color", default="#FFD200")
    ap.add_argument("--opacity", type=float, default=1.0)
    ap.add_argument("--report", help="write the chosen candidate as JSON")
    a = ap.parse_args()

    frame = Image.open(a.frame).convert("RGB")
    W, H = frame.size
    mask = load_mask(a.mask, frame.size)
    for p in a.extra_masks:
        mask = np.maximum(mask, load_mask(p, frame.size))
    ys = np.where(mask.max(axis=1) > 0.5)[0]
    top = int(ys.min()) if len(ys) else H // 2          # head line of the subject

    best = None
    for frac in [float(x) for x in a.sizes.split(",")]:
        px = int(H * frac)
        for cy in np.linspace(top - 0.1 * H, top + 0.25 * H, 9):      # centred near the head
            for cx in np.linspace(0.30 * W, 0.70 * W, 9):
                if not fits(a.text, a.font, px, frame.size, (int(cx), int(cy))):
                    continue
                alpha = text_alpha(a.text, a.font, px, frame.size, (int(cx), int(cy)))
                total = alpha.sum()
                if total < 1:
                    continue
                hidden = float((alpha * mask).sum() / total)
                if not (a.min_hidden <= hidden <= a.max_hidden):
                    continue
                if best is None:
                    best = (px, int(cx), int(cy), hidden)
                    break
            if best:
                break
        if best:
            break
    if not best:
        sys.exit(f"no position keeps {a.min_hidden:.0%}-{a.max_hidden:.0%} of the letters behind the subject; "
                 "shorten the text, move it to one side with a different mask, or relax --max-hidden")
    px, cx, cy, hidden = best
    alpha = text_alpha(a.text, a.font, px, frame.size, (cx, cy)) * a.opacity
    base = np.asarray(frame, dtype=np.float32)
    color = np.array([int(a.color[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
    own = load_mask(a.mask, frame.size)                  # only this frame's mask hides the letters
    visible = alpha * (1.0 - own)
    out = base * (1 - visible[..., None]) + color * visible[..., None]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.output)
    info = {"font_px": px, "center": [cx, cy], "hidden_share": round(hidden, 3), "output": a.output}
    print(json.dumps(info))
    if a.report:
        json.dump(info, open(a.report, "w"), indent=1)


if __name__ == "__main__":
    main()
