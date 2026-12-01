#!/usr/bin/env python3
"""Video-damage overlay frames and print/analog textures, with Pillow + numpy only.

Two things in one file:

1. `overlay`  writes a numbered PNG sequence of tape-damage frames (static, tracking bands, drop-out
   lines, head-switch bar, a textured roll bar on heavy hits) drawn on BLACK, to be composited in
   `screen` blend mode above everything, text included. Schedule: a quiet base level with some frames
   skipped, optional heavier frames on given hit frames (three frames each).
2. `texture`  applies one still-image texture to a picture: grain, line screen, halftone, 1-bit dither,
   pixel grid, negative, slices (glitch), old-film.

Recipes are the ones that shipped in a fast-cut vertical reading edit (see skills/video-damage-and-print-textures).

Examples
  python damage_overlay.py overlay --out dmg --frames 90 --fps 30 --base 1 --skip 0.3 --hits 12 47 80
  ffmpeg -i base.mp4 -framerate 30 -i dmg/dmg_%04d.png -filter_complex "[0][1]blend=all_mode=screen" -c:a copy out.mp4
  python damage_overlay.py texture halftone in.jpg out.png
  python damage_overlay.py texture oldfilm in.jpg out.png --seed 4
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

TINTS = [(1, 1, 1), (1, 1, 1), (0.4, 1, 1), (1, 0.4, 1), (1, 1, 0.4)]  # white, white, cyan, magenta, yellow


def hblur(a: np.ndarray, k: int) -> np.ndarray:
    """Horizontal box blur of a 2-D array (cumulative sum, edges clamped)."""
    k |= 1
    pad = k // 2
    p = np.pad(a, ((0, 0), (pad + 1, pad)), mode="edge")
    c = np.cumsum(p, axis=1)
    return (c[:, k:] - c[:, :-k]) / k


def damage_frame(level: int, seed: int, size=(1080, 1920)) -> Image.Image:
    """Recipe at half resolution, upscaled bilinear. level 1 = static + thin lines, 2 = + tracking bands,
    3 = + a wide, TEXTURED roll bar (a flat bar looks fake)."""
    rng = np.random.default_rng(seed)
    W, H = size[0] // 2, size[1] // 2
    a = np.zeros((H, W, 3), np.float32)
    a += (rng.random((H, W, 1)) ** 7) * (0.10 + 0.07 * level)                       # static
    for _ in range(int(rng.integers(level, 2 * level + 2))):                          # tracking bands
        y = int(rng.integers(0, H - 60))
        hh = int(rng.integers(5, 16 + 26 * level))
        n = hblur(rng.random((hh, W)).astype(np.float32), int(rng.integers(21, 91)))
        n = np.clip((n - 0.5) * 9, 0, 1) * rng.uniform(0.45, 0.95)
        env = np.sin(np.linspace(0, np.pi, hh))[:, None] ** 0.6
        a[y: y + hh] += (n * env)[..., None] * np.array(TINTS[int(rng.integers(0, len(TINTS)))])[None, None, :]
    for _ in range(int(rng.integers(1 + level, 4 + 3 * level))):                      # drop-out lines
        y = int(rng.integers(0, H - 3))
        x0 = int(rng.integers(0, W - 80))
        ww = int(rng.integers(40, W // (1 if level > 1 else 2)))
        a[y: y + int(rng.integers(1, 3)), x0: x0 + ww] += rng.uniform(0.6, 1)
    n = hblur(rng.random((16, W)).astype(np.float32), 15)                               # head-switch bar
    a[H - 16:] += np.clip((n - 0.45) * 6, 0, 1)[..., None] * 0.8
    if level >= 3:                                                                      # roll bar
        y = int(rng.integers(H // 6, H * 5 // 6))
        hh = int(rng.integers(40, 130))
        n = hblur(rng.random((hh, W)).astype(np.float32), 121)
        env = np.sin(np.linspace(0, np.pi, hh))[:, None]
        a[y: y + hh] += ((0.05 + np.clip((n - 0.47) * 5, 0, 1) * 0.22) * env)[..., None] * np.array(TINTS[int(rng.integers(0, len(TINTS)))])[None, None, :]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize(size, Image.BILINEAR)


def cmd_overlay(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    pools: dict[int, list[Image.Image]] = {}
    heavy = set()
    for h in a.hits:
        heavy |= {h, h + 1, h + 2}
    black = Image.new("RGB", (a.width, a.height), (0, 0, 0))
    written = 0
    for f in range(a.frames):
        lv = 3 if f in heavy else a.base
        if lv < 3 and rng.random() < a.skip:
            black.save(out / f"dmg_{f:04d}.png")                                       # skipped frame = clean
            continue
        pool = pools.setdefault(lv, [damage_frame(lv, 1000 + lv * 100 + k, (a.width, a.height)) for k in range(6 if lv == 3 else 10)])
        im = pool[int(rng.integers(0, len(pool)))]
        if rng.random() < 0.5:
            im = ImageOps.mirror(im)
        im.save(out / f"dmg_{f:04d}.png")
        written += 1
    print(f"{a.frames} frames in {out} ({written} damaged, {a.frames - written} clean). Heavy hits at frames: {sorted(a.hits)}")
    print("On each heavy hit also: displace the scene's text for two frames (x +16px, skewX 7deg, then x -11px, skewX -5deg), "
          "and play a 0.2 s burst of gated, high-passed noise.")


# ---------- textures ----------

def grain(im, k=0.6, seed=0):
    rng = np.random.default_rng(seed)
    w, h = im.size
    n = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1, 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n[..., 0] * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) - 128
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    a = (a - 128) * (1 + 0.14 * k) + 128 + n[..., None] * (36 / 40) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def line_screen(im, period=10, angle=38, wash=0.22, duty=0.30, k=0.5, paper=(252, 238, 214)):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    a = a * (1 - wash) + np.array(paper, np.float32) * wash
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    t = np.deg2rad(angle)
    u = (xx * np.cos(t) + yy * np.sin(t)) % period
    line = (u < period * duty)[..., None]
    a = np.where(line, a * (1 - k) + np.array(paper, np.float32) * k, a)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def halftone(im, cell=11, ink=(18, 22, 48), paper=(244, 232, 206)):
    g = np.asarray(ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.GaussianBlur(cell / 2))).astype(np.float32) / 255
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = np.cos(np.pi / 4), np.sin(np.pi / 4)
    u, v = xx * c + yy * s, -xx * s + yy * c
    cu, cv = (np.floor(u / cell) + 0.5) * cell, (np.floor(v / cell) + 0.5) * cell
    px, py = (cu * c - cv * s).astype(int).clip(0, w - 1), (cu * s + cv * c).astype(int).clip(0, h - 1)
    r = np.sqrt(np.clip(1 - g[py, px], 0, 1)) * cell * 0.74
    dist = np.sqrt((u - cu) ** 2 + (v - cv) ** 2)
    dot = (dist < r)[..., None]
    out = np.where(dot, np.array(ink, np.float32), np.array(paper, np.float32))
    return Image.fromarray(out.astype(np.uint8))


def bayer(n):
    m = np.array([[0, 2], [3, 1]], np.float32)
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return m / (m.size)


def dither(im, cell=5, tint=(80, 220, 240)):
    g = np.asarray(ImageOps.autocontrast(im.convert("L")).resize((im.width // cell, im.height // cell), Image.BILINEAR)).astype(np.float32) / 255
    th = np.tile(bayer(4), (g.shape[0] // 4 + 1, g.shape[1] // 4 + 1))[: g.shape[0], : g.shape[1]]
    bit = (g > th).astype(np.uint8) * 255
    bit = Image.fromarray(bit).resize(im.size, Image.NEAREST)
    return ImageOps.colorize(bit, (0, 0, 0), tint)


def pixel_grid(im, step=6, k=0.5):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    a[::step] *= 1 - k
    a[:, ::step] *= 1 - k
    return Image.fromarray(a.astype(np.uint8))


def negative(im):
    return ImageEnhance.Brightness(ImageOps.invert(im.convert("RGB"))).enhance(0.72)  # keeps white text readable


def slices(im, seed=1, n=10, amp=200):
    rng = np.random.default_rng(seed)
    a = np.asarray(im.convert("RGB")).copy()
    h = a.shape[0]
    cuts = np.sort(rng.integers(0, h, n))
    for y0, y1 in zip(cuts[:-1:2], cuts[1::2]):
        a[y0:y1] = np.roll(a[y0:y1], int(rng.integers(-amp, amp)), axis=1)
    return Image.fromarray(a)


def oldfilm(im, seed=0, gate=True):
    rng = np.random.default_rng(seed)
    g = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(g).astype(np.float32)
    a = (a - 128) * 1.18 + 128
    a *= rng.uniform(0.80, 1.08)                                                       # flicker
    a += rng.normal(0, 15, a.shape)                                                    # coarse noise
    h, w = a.shape
    for _ in range(int(rng.integers(0, 4)) if rng.random() < 0.75 else 0):             # vertical scratches
        x = int(rng.integers(0, w))
        a[:, max(0, x - 1): x + 1] += rng.choice([-60, 80])
    for _ in range(int(rng.integers(2, 7))):                                           # dust
        r = int(rng.integers(1, 4))
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        a[max(0, y - r): y + r, max(0, x - r): x + r] += rng.choice([-90, 90])
    a = np.roll(a, int(rng.integers(-3, 4)), axis=0)                                   # gate weave
    rgb = np.clip(a, 0, 255)[..., None] * np.array([1.0, 0.98, 0.93])
    if gate:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        rgb *= np.clip(1.12 - 0.5 * d ** 2.2, 0, 1.1)[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


TEXTURES = {
    "grain": lambda im, a: grain(im, a.strength, a.seed),
    "lines": lambda im, a: line_screen(im),
    "halftone": lambda im, a: halftone(im),
    "dither": lambda im, a: dither(im),
    "grid": lambda im, a: pixel_grid(im),
    "negative": lambda im, a: negative(im),
    "slices": lambda im, a: slices(im, a.seed),
    "oldfilm": lambda im, a: oldfilm(im, a.seed),
}


def cmd_texture(a):
    im = Image.open(a.src).convert("RGB")
    TEXTURES[a.name](im, a).save(a.dst)
    print(a.name, "->", a.dst, "- re-check text legibility on this frame: line screen and halftone raise the background brightness")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("overlay", help="write a PNG sequence of tape damage on black")
    o.add_argument("--out", default="dmg")
    o.add_argument("--frames", type=int, required=True)
    o.add_argument("--fps", type=int, default=30)
    o.add_argument("--base", type=int, choices=[1, 2], default=1, help="base damage level (1 quiet, 2 for the first 3-4 frames of a section)")
    o.add_argument("--skip", type=float, default=0.3, help="share of frames left clean (damage that never stops reads as a filter)")
    o.add_argument("--hits", type=int, nargs="*", default=[], help="start frames of heavy hits (3 frames each, land them on words)")
    o.add_argument("--width", type=int, default=1080)
    o.add_argument("--height", type=int, default=1920)
    o.add_argument("--seed", type=int, default=7)
    o.set_defaults(fn=cmd_overlay)
    t = sub.add_parser("texture", help="apply one texture to a picture")
    t.add_argument("name", choices=sorted(TEXTURES))
    t.add_argument("src")
    t.add_argument("dst")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--strength", type=float, default=0.6, help="grain strength: 0.35 on cards, 0.6-1.0 on holds")
    t.set_defaults(fn=cmd_texture)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
