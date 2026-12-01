#!/usr/bin/env python3
"""Cut a statue or bust photographed against a dark, plain background (museum shot) to a transparent PNG.

Method (from an essay that closed on a bust under a single white word):
  luminance > threshold separates pale marble from the dark ground; opening removes specks; the biggest blob is kept;
  closing + "fill every row between its left and right edge" + hole filling stop the mouth and shadows from
  becoming holes; a 3 px blur softens the edge; the last 14 % of the height fades to transparent so the cut at the
  bottom never shows. Always look at the preview on red before using it.
Photos with railings or light backgrounds give dirty edges: choose another photo.

  python cutout_dark_bg.py bust.jpg bust.png [--threshold 58] [--width 900] [--fade 0.14] [--preview prev.png]

Needs Python 3.10+, Pillow, numpy and scipy.
"""
import argparse
import sys

import numpy as np
from PIL import Image, ImageFilter

try:
    from scipy import ndimage as nd
except ImportError:
    sys.exit("scipy is required: pip install scipy")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--threshold", type=float, default=58, help="luminance 0-255 between marble and background")
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--fade", type=float, default=0.14, help="share of the height that fades out at the bottom")
    ap.add_argument("--preview", help="write a preview of the cut-out on red")
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGB")
    lum = np.asarray(im).astype(np.float32).mean(2)
    fg = nd.binary_opening(lum > a.threshold, iterations=3)
    lab, n = nd.label(fg)
    if n == 0:
        sys.exit("nothing above the threshold: lower --threshold")
    sizes = nd.sum(fg, lab, range(1, n + 1))
    fg = lab == (1 + int(np.argmax(sizes)))
    fg = nd.binary_closing(fg, iterations=8)
    for y in range(fg.shape[0]):
        xs = np.where(fg[y])[0]
        if len(xs):
            fg[y, xs[0]: xs[-1] + 1] = True
    fg = nd.binary_fill_holes(fg)
    m = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
    H = m.shape[0]
    fade = np.ones(H)
    y0 = int(H * (1 - a.fade))
    fade[y0:] = np.linspace(1, 0, H - y0) ** 1.3
    out = im.copy()
    out.putalpha(Image.fromarray((m * fade[:, None]).clip(0, 255).astype(np.uint8)))
    out = out.resize((a.width, int(a.width * H / im.width)), Image.LANCZOS)
    out.save(a.dst)
    if a.preview:
        pv = Image.new("RGB", out.size, (215, 38, 30))
        pv.paste(out, (0, 0), out)
        pv.thumbnail((450, 800))
        pv.save(a.preview)
    print("wrote", a.dst, out.size, "- look at the preview on red before using it")


if __name__ == "__main__":
    main()
