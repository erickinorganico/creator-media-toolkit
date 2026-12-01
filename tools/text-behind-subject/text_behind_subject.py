#!/usr/bin/env python3
"""Put a big word BEHIND the subject of a picture (plate + text + cut-out + small words in front).

Stack, bottom to top:  plate  ->  big word  ->  subject cut-out (slightly larger, for parallax)  ->  small words.

The script also reports how much of every letter the subject hides, so you can obey the
one rule that matters: the subject may cover the lower part of one or two letters, never the
stroke that tells one letter from another (the leg of an R, the bar of an E, the tail of a Q).

Needs Python 3.10+, Pillow and numpy. Optional: `rembg` (subject cut-out of people/objects),
`scipy` (cleaner luminance masks). Nothing else.

Examples
  # 1. subject cut-out by luminance (dark statue on a light sky, or reverse with --lum light)
  python text_behind_subject.py plate.jpg out.png --text FALLIBLE --mask lum --lum dark

  # 2. an RGBA cut-out you made elsewhere (any editor, rembg, a model)
  python text_behind_subject.py plate.jpg out.png --text TIME --mask file --mask-file cutout.png

  # 3. rembg (pip install rembg) and write the layers for animation in an editor
  python text_behind_subject.py plate.jpg out.png --text FREE --mask rembg --layers-dir layers/

  # 4. several lines of small words in front
  python text_behind_subject.py plate.jpg out.png --text MIND --small "the|x=120,y=1400" --small "of a man|x=300,y=1400"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

FONT_CANDIDATES = [
    "Montserrat-BlackItalic.ttf", "Montserrat-Black.ttf", "Montserrat[wght].ttf",
    "/usr/share/fonts/truetype/montserrat/Montserrat-Black.ttf",
    "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf",
    "/Library/Fonts/Montserrat-Black.ttf", "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf",
]


def load_font(path: str | None, size: int) -> ImageFont.FreeTypeFont:
    for cand in ([path] if path else []) + FONT_CANDIDATES:
        try:
            font = ImageFont.truetype(cand, size)
            if path is None and "[wght]" in cand:
                try:
                    font.set_variation_by_name("Black")
                except Exception:
                    pass
            return font
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def parse_color(text: str) -> tuple[int, int, int]:
    text = text.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def fit_cover(img: Image.Image, size: tuple[int, int], extend_top: float) -> Image.Image:
    """Scale to cover `size`. With extend_top > 0 the picture is first extended upwards with its own
    top-edge colour (a soft ramp), which makes room for a word above the subject's head."""
    w, h = size
    if extend_top > 0:
        arr = np.asarray(img.convert("RGB")).astype(np.float32)
        pad = int(img.height * extend_top)
        edge = arr[: max(4, img.height // 40)].mean(0, keepdims=True)
        edge = np.asarray(Image.fromarray(edge.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)))
        ext = np.concatenate([np.repeat(edge, pad, 0).astype(np.float32), arr], 0)
        ramp = np.linspace(0, 1, int(pad * 0.9))[:, None, None] ** 1.5
        blend = ext.copy()
        blend[pad: pad + len(ramp)] = np.repeat(edge, len(ramp), 0) * (1 - ramp) + ext[pad: pad + len(ramp)] * ramp
        ext = blend
        img = Image.fromarray(np.clip(ext, 0, 255).astype(np.uint8))
    scale = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left, top = (img.width - w) // 2, (img.height - h) // 2
    if extend_top > 0:
        top = 0  # keep the extended area; anchor to the top
    return img.crop((left, top, left + w, top + h))


# ---------- subject masks ----------

def mask_lum(img: Image.Image, mode: str, thresh: float | None) -> np.ndarray:
    """Subject = darker (mode dark) or lighter (mode light) than the background. Works for statues
    against sky, silhouettes, dark masses against clouds; fails on busy backgrounds. Always look at --debug."""
    lab = np.asarray(img.convert("L")).astype(np.float32)
    rgb = np.asarray(img.convert("RGB")).astype(np.float32)
    blue = rgb[..., 2] - rgb[..., :2].mean(-1)  # sky is bluer than the subject
    score = lab - 1.2 * blue * 0.5 if mode == "light" else -(lab - 1.2 * blue * 0.5)
    top = score[: int(score.shape[0] * 0.7)]
    if thresh is None:  # Otsu on the upper 70 %
        hist, edges = np.histogram(top, bins=128)
        p = hist / hist.sum()
        omega = np.cumsum(p)
        mu = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
        sigma = (mu[-1] * omega - mu) ** 2 / (omega * (1 - omega) + 1e-9)
        thresh = float((edges[:-1][np.argmax(sigma)] + edges[1:][np.argmax(sigma)]) / 2)
    mask = (score > thresh).astype(np.uint8) * 255
    im = Image.fromarray(mask).filter(ImageFilter.MedianFilter(9))
    try:  # keep the biggest blob and fill holes when scipy is around
        from scipy import ndimage as nd
        arr = np.asarray(im) > 127
        lab_, n = nd.label(arr)
        if n:
            sizes = nd.sum(arr, lab_, range(1, n + 1))
            arr = lab_ == (1 + int(np.argmax(sizes)))
            arr = nd.binary_fill_holes(nd.binary_closing(arr, iterations=6))
        im = Image.fromarray(arr.astype(np.uint8) * 255)
    except ImportError:
        im = im.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    return np.asarray(im)


def mask_rembg(img: Image.Image) -> np.ndarray:
    try:
        from rembg import remove
    except ImportError:
        sys.exit("rembg is not installed: pip install rembg  (or use --mask lum / --mask file)")
    out = remove(img.convert("RGB"))
    return np.asarray(out.getchannel("A"))


def get_mask(args, plate: Image.Image) -> np.ndarray:
    if args.mask == "none":
        return np.zeros((plate.height, plate.width), np.uint8)
    if args.mask == "file":
        if not args.mask_file:
            sys.exit("--mask file needs --mask-file (RGBA PNG or a grey mask)")
        m = Image.open(args.mask_file)
        m = m.getchannel("A") if m.mode in ("RGBA", "LA") else m.convert("L")
        return np.asarray(m.resize(plate.size, Image.LANCZOS))
    if args.mask == "rembg":
        return mask_rembg(plate)
    return mask_lum(plate, args.lum, args.lum_threshold)


# ---------- composition ----------

def draw_big_word(size, text, font, color, x, baseline, tracking, stretch_y, align):
    """Draws the word letter by letter on a transparent layer; returns (layer, per-letter boxes)."""
    W, H = size
    widths = [font.getlength(c) + tracking for c in text]
    total = sum(widths) - tracking
    x0 = x - total / 2 if align == "c" else x - total if align == "r" else x
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    boxes = []
    cur = x0
    asc, desc = font.getmetrics()
    for ch, w in zip(text, widths):
        tile = Image.new("RGBA", (int(w + 40), asc + desc + 20), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((10, 10), ch, font=font, fill=color + (255,))
        if stretch_y != 1.0:
            tile = tile.resize((tile.width, max(1, round(tile.height * stretch_y))), Image.LANCZOS)
        top = round(baseline - (asc + 10) * stretch_y)
        layer.paste(tile, (round(cur - 10), top), tile)
        alpha = np.asarray(tile.getchannel("A")) > 20
        ys, xs = np.nonzero(alpha)
        if len(xs):
            boxes.append((ch, round(cur - 10) + xs, top + ys))
        else:
            boxes.append((ch, np.array([], int), np.array([], int)))
        cur += w
    return layer, boxes


def letter_report(boxes, mask: np.ndarray, size):
    W, H = size
    rows = []
    for ch, xs, ys in boxes:
        if ch.strip() == "" or len(xs) == 0:
            continue
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        xs, ys = xs[ok], ys[ok]
        hidden = float((mask[ys, xs] > 127).mean()) if len(xs) else 0.0
        rows.append((ch, hidden))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plate", help="background picture (any size)")
    ap.add_argument("out", help="output image (PNG or JPG)")
    ap.add_argument("--text", required=True, help="the big word behind the subject")
    ap.add_argument("--size", default="1080x1920", help="canvas, default 1080x1920")
    ap.add_argument("--font", help="TTF/OTF for the big word (default: Montserrat Black if found)")
    ap.add_argument("--font-size", type=int, help="font size in px (default: fit to --width)")
    ap.add_argument("--width", type=int, default=900, help="target width of the word when --font-size is not set (px)")
    ap.add_argument("--x", type=int, help="anchor x (default: centre)")
    ap.add_argument("--baseline", type=int, help="y of the baseline of the big word (default: 36 %% of the height)")
    ap.add_argument("--align", choices=["l", "c", "r"], default="c")
    ap.add_argument("--stretch-y", type=float, default=1.6, help="vertical stretch of the letters (1.6 = tall, condensed look)")
    ap.add_argument("--tracking", type=float, default=0.0, help="extra px between letters")
    ap.add_argument("--color", default="#FFFFFF", help="word colour, e.g. #DA162C")
    ap.add_argument("--glow", type=float, default=0.0, help="soft glow radius around the word (px), 0 = none")
    ap.add_argument("--mask", choices=["lum", "rembg", "file", "none"], default="lum")
    ap.add_argument("--mask-file")
    ap.add_argument("--lum", choices=["dark", "light"], default="dark", help="lum mask: subject darker or lighter than the background")
    ap.add_argument("--lum-threshold", type=float)
    ap.add_argument("--feather", type=float, default=2.0, help="blur of the mask edge (px)")
    ap.add_argument("--subject-scale", type=float, default=1.04, help="cut-out is this much larger than the plate (parallax)")
    ap.add_argument("--extend-top", type=float, default=0.0, help="extend the plate upwards by this fraction of its height (room for the word); use >= 0.3")
    ap.add_argument("--dark", type=float, default=1.0, help="multiply the plate brightness (a pale plate needs ~0.6 for a white word)")
    ap.add_argument("--small", action="append", default=[], metavar='"text|x=..,y=..,size=..,color=#fff"',
                    help="small word(s) in FRONT of the subject; repeatable")
    ap.add_argument("--small-font", help="TTF for the small words (default: same as --font)")
    ap.add_argument("--layers-dir", help="also write plate.jpg, word.png, subject.png here (to animate in an editor)")
    ap.add_argument("--max-hidden", type=float, default=0.45, help="warn if the subject hides more than this share of a letter")
    ap.add_argument("--debug", action="store_true", help="write <out>.mask.png and print the per-letter report")
    args = ap.parse_args()

    W, H = (int(v) for v in args.size.lower().split("x"))
    src = Image.open(args.plate).convert("RGB")
    plate = fit_cover(src, (W, H), args.extend_top)
    if args.dark != 1.0:
        plate = Image.fromarray(np.clip(np.asarray(plate) * args.dark, 0, 255).astype(np.uint8))
    mask = get_mask(args, plate)
    mask_img = Image.fromarray(mask).filter(ImageFilter.GaussianBlur(args.feather)) if args.feather else Image.fromarray(mask)

    # subject layer, a little bigger than the plate (parallax)
    subject = plate.convert("RGBA")
    subject.putalpha(mask_img)
    if args.subject_scale != 1.0:
        w2, h2 = round(W * args.subject_scale), round(H * args.subject_scale)
        big = subject.resize((w2, h2), Image.LANCZOS)
        subject = big.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
        mask = np.asarray(subject.getchannel("A"))

    color = parse_color(args.color)
    if args.font_size:
        font = load_font(args.font, args.font_size)
    else:  # fit the word to --width
        probe = load_font(args.font, 200)
        w200 = sum(probe.getlength(c) for c in args.text)
        usable = args.width - args.tracking * (len(args.text) - 1)
        font = load_font(args.font, max(20, int(200 * usable / max(w200, 1))))
    baseline = args.baseline if args.baseline is not None else int(H * 0.36)
    x = args.x if args.x is not None else (W // 2 if args.align == "c" else int(W * 0.1))
    word, boxes = draw_big_word((W, H), args.text, font, color, x, baseline, args.tracking, args.stretch_y, args.align)
    if args.glow > 0:
        halo = word.filter(ImageFilter.GaussianBlur(args.glow))
        word = Image.alpha_composite(halo, word)

    canvas = plate.convert("RGBA")
    canvas.alpha_composite(word)
    canvas.alpha_composite(subject)

    front = ImageDraw.Draw(canvas)
    small_font_path = args.small_font or args.font
    for spec in args.small:
        text, _, opts = spec.partition("|")
        kv = dict(p.split("=", 1) for p in opts.split(",") if "=" in p)
        f = load_font(small_font_path, int(kv.get("size", 96)))
        front.text((int(kv.get("x", 112)), int(kv.get("y", int(H * 0.72)))), text, font=f,
                   fill=parse_color(kv.get("color", "#FFFFFF")) + (255,))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    final = canvas.convert("RGB")
    final.save(out, quality=93) if out.suffix.lower() in (".jpg", ".jpeg") else final.save(out)
    if args.layers_dir:
        d = Path(args.layers_dir)
        d.mkdir(parents=True, exist_ok=True)
        plate.save(d / "plate.jpg", quality=93)
        word.save(d / "word.png")
        subject.save(d / "subject.png")

    report = letter_report(boxes, mask, (W, H))
    if args.debug:
        Image.fromarray(mask).save(str(out) + ".mask.png")
    hidden_letters = [(c, h) for c, h in report if h > 0.12]
    print(f"wrote {out}  (font {font.size}px, word width ~{int(sum(font.getlength(c) for c in args.text))}px)")
    print("hidden share per letter: " + " ".join(f"{c}:{h:.0%}" for c, h in report))
    if any(h > args.max_hidden for _, h in report):
        print(f"WARNING: a letter is more than {args.max_hidden:.0%} hidden; the word may read as another word. "
              "Move the word, shrink it, split it either side of the head, or put it in front.")
    if len(hidden_letters) > 2:
        print("WARNING: more than two letters are partly hidden; the subject may be too wide for this word.")
    if not args.debug:
        print("tip: add --debug and look at the .mask.png before trusting a luminance mask")


if __name__ == "__main__":
    main()
