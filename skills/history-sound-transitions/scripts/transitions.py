#!/usr/bin/env python3
"""Transitions with a material cause for code-built (Pillow) pieces.

Each function takes `old` and `new` RGBA images of the SAME size and p in 0..1, and is deterministic (seeded).
  tear   torn paper edge sweeps across            -> time or place jump          -> sound: paper tear at t0
  push   the sheet slides up                      -> consequence ("so...")       -> sound: paper swish
  page   a page turns                             -> the same document continues -> sound: paper swish
  ink    an ink stain grows from (cx, cy)         -> writing, spirit, spill      -> sound: pencil or nothing
  bars   bars drop and cut                        -> confinement                 -> sound: low mallet + hit

Test:  python transitions.py --demo strip.jpg      (5 types x 5 instants; open it and look at p = 0.5)
Colours are parameters (INK, PAPER); change them to your series palette.
"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

INK = (36, 61, 60)
PAPER = (250, 242, 226)


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def _torn_edge(seed, w, h, x0):
    rnd = random.Random(seed)
    n = 48
    return [(x0 + i * h / n * 0.08 + rnd.uniform(-18, 18), i * h / n) for i in range(n + 1)]


def tear(old, new, p, seed=1):
    w, h = old.size
    x0 = w + 120 - (w + 280) * ease(p)
    edge = _torn_edge(seed, w, h, x0)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(edge + [(w + 400, h + 10), (w + 400, -10)], fill=255)
    out = old.copy()
    out.paste(new, (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.line(edge, fill=PAPER, width=8)
    d.line([(x - 8, y) for x, y in edge], fill=INK, width=2)
    return out


def push(old, new, p):
    w, h = old.size
    k = ease(p)
    out = Image.new("RGBA", (w, h))
    out.paste(old, (0, round(-h * k)))
    out.paste(new, (0, round(h * (1 - k))))
    ImageDraw.Draw(out).line((0, h * (1 - k), w, h * (1 - k)), fill=INK, width=4)
    return out


def page(old, new, p):
    w, h = old.size
    k = ease(p)
    x = round(w * (1 - k))
    out = old.copy()
    if x < w:
        out.paste(new.crop((0, 0, w - x, h)), (x, 0))
    shadow = Image.new("RGBA", (60, h), (*INK, 90)).filter(ImageFilter.GaussianBlur(14))
    out.alpha_composite(shadow, (max(0, x - 50), 0))
    return out


def ink(old, new, p, cx=None, cy=None, seed=1):
    w, h = old.size
    cx = w / 2 if cx is None else cx
    cy = h * 0.6 if cy is None else cy
    r = ease(p) * 1.4 * max(w, h)
    mask = Image.new("L", (w, h), 0)
    pts = [(cx + r * (1 + .12 * math.sin(a * 5 + seed) + .06 * math.sin(a * 11)) * math.cos(a),
            cy + r * (1 + .12 * math.sin(a * 5 + seed)) * math.sin(a)) for a in [i / 90 * math.tau for i in range(90)]]
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    ring = Image.new("RGBA", (w, h), (*INK, 0))
    ring.putalpha(mask.filter(ImageFilter.MaxFilter(31)))
    out = old.copy()
    out.alpha_composite(ring)
    out.paste(new, (0, 0), mask)
    return out


def bars(old, new, p, n=6):
    if p >= 0.8:
        return new
    w, h = old.size
    out = old.copy()
    d = ImageDraw.Draw(out)
    y = -h + h * ease(p * 1.25)
    for i in range(n):
        x = (i + .5) * w / n
        d.rectangle((x - 16, y, x + 16, y + h), fill=(52, 54, 54), outline=INK, width=3)
    for yy in (y + h * .18, y + h * .82):
        d.rectangle((0, yy - 14, w, yy + 14), fill=(52, 54, 54), outline=INK, width=3)
    return out


ALL = [tear, push, page, ink, bars]

if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv or "--demo" not in sys.argv:
        print(__doc__)
        sys.exit(0)
    w, h = 270, 480
    a = Image.new("RGBA", (w, h), (196, 170, 128, 255))
    b = Image.new("RGBA", (w, h), (28, 52, 56, 255))
    ImageDraw.Draw(a).text((20, 20), "A", fill=INK)
    ImageDraw.Draw(b).text((20, 20), "B", fill=PAPER)
    ps = [.1, .3, .5, .7, .9]
    sheet = Image.new("RGB", (w * len(ps), h * len(ALL)))
    for r, fn in enumerate(ALL):
        for c, p in enumerate(ps):
            sheet.paste(fn(a, b, p).convert("RGB"), (c * w, r * h))
    out = sys.argv[sys.argv.index("--demo") + 1]
    sheet.save(out, quality=85)
    print("wrote", out, [f.__name__ for f in ALL])
