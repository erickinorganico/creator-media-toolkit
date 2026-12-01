#!/usr/bin/env python3
"""Render a 3.3 s "painting edit" opener as numbered PNG frames (and optionally an MP4), Pillow + numpy only.

Timeline at 30 fps (99 frames), the structure that was built for a vertical reading series:
  0.0-0.9 s   SLIT      black; a diagonal strip of light opens on a recognisable detail (eyes, hands);
                        at 0.5 s it cuts to a second detail with the opposite tilt; author name and source underneath
  0.9-1.1 s   BEAT      black, only the author's name
  1.1 s       FLASH     white, decays over 4 frames
  1.1-2.9 s   HERO      the painting full frame; the camera pulls back with 3-layer parallax (plate, word, cut-out of the
                        subject 5 % larger); the phrase in light italic word by word; the KEYWORD in black condensed
                        (78 % width) enters as an outline for 3 frames, fills with the accent colour, and throws two outline echoes
  2.9-3.3 s   CUTS      three 4-frame cuts of the painting, each with a different move (push, pan, tilt)
The body of the video starts after that (join with ffmpeg; cross it with a radial blur if you like).

It is a sketch of the technique, not a finished editor: use it to prototype, or as a reference for what to animate in HyperFrames/Tesseract.
Needs Pillow + numpy (+ ffmpeg for --video). Reuses ../text-behind-subject/text_behind_subject.py for fonts and the luminance mask;
--mask rembg needs `pip install rembg`; --mask file takes an RGBA cut-out.

  python painting_opener.py art.jpg out_frames --author "A. PAINTER" --source "Title, 1650" \\
      --phrase "Before" --keyword TIME --detail1 0.5,0.3,2.2 --detail2 0.45,0.6,2.0 --mask lum --video opener.mp4
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tbs", HERE.parent / "text-behind-subject" / "text_behind_subject.py")
tbs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tbs)  # type: ignore[union-attr]

FPS = 30


def ease_out(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def crop_detail(art: Image.Image, cx: float, cy: float, zoom: float, size) -> Image.Image:
    W, H = size
    bh = min(art.height, art.width * H / W) / zoom
    bw = bh * W / H
    x = min(max(cx * art.width - bw / 2, 0), art.width - bw)
    y = min(max(cy * art.height - bh / 2, 0), art.height - bh)
    return art.crop((int(x), int(y), int(x + bw), int(y + bh))).resize(size, Image.LANCZOS)


def slit_mask(size, progress: float, tilt_deg: float) -> Image.Image:
    """Diagonal strip through the centre; `progress` 0..1 is how open it is (0 = a hairline)."""
    W, H = size
    diag = math.hypot(W, H)
    half = max(1.0, progress * diag * 0.36)
    t = math.radians(tilt_deg)
    nx, ny = math.cos(t), math.sin(t)          # normal of the strip
    m = Image.new("L", size, 0)
    px, py = W / 2, H / 2
    # strip as a long polygon
    dx, dy = -ny * diag, nx * diag
    pts = [(px + dx + nx * half, py + dy + ny * half), (px - dx + nx * half, py - dy + ny * half),
           (px - dx - nx * half, py - dy - ny * half), (px + dx - nx * half, py + dy - ny * half)]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(2))


def spaced(draw, text, font, center_x, y, fill, spacing):
    widths = [font.getlength(c) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center_x - total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=font, fill=fill)
        x += w + spacing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("art")
    ap.add_argument("out")
    ap.add_argument("--author", required=True)
    ap.add_argument("--source", default="")
    ap.add_argument("--phrase", required=True, help="small phrase before the keyword")
    ap.add_argument("--keyword", required=True)
    ap.add_argument("--accent", default="#DA162C")
    ap.add_argument("--detail1", default="0.5,0.3,2.2", help="cx,cy,zoom of the first slit detail (a face, a hand)")
    ap.add_argument("--detail2", default="0.5,0.6,2.0")
    ap.add_argument("--mask", choices=["lum", "rembg", "file", "none"], default="lum")
    ap.add_argument("--mask-file")
    ap.add_argument("--lum", choices=["dark", "light"], default="dark")
    ap.add_argument("--font")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--video")
    a = ap.parse_args()

    W, H = (int(v) for v in a.size.lower().split("x"))
    size = (W, H)
    art = Image.open(a.art).convert("RGB")
    plate = tbs.fit_cover(art, size, 0.0)
    class M: pass
    m = M(); m.mask, m.mask_file, m.lum, m.lum_threshold = a.mask, a.mask_file, a.lum, None
    mask = Image.fromarray(tbs.get_mask(m, plate)).filter(ImageFilter.GaussianBlur(2))
    subject = plate.convert("RGBA"); subject.putalpha(mask)

    accent = tbs.parse_color(a.accent)
    d1 = [float(v) for v in a.detail1.split(",")]
    d2 = [float(v) for v in a.detail2.split(",")]
    f_small = tbs.load_font(a.font, int(W * 0.026))
    f_phrase = tbs.load_font(a.font, int(W * 0.085))
    kw_size = 200
    probe = tbs.load_font(a.font, kw_size)
    kw_w = sum(probe.getlength(c) for c in a.keyword)
    f_kw = tbs.load_font(a.font, max(30, int(kw_size * (W * 0.86 / 0.78) / max(kw_w, 1) * 0.78)))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("f_*.png"):
        old.unlink()

    def title_block(img, alpha=1.0):
        d = ImageDraw.Draw(img)
        col = (int(235 * alpha),) * 3
        spaced(d, a.author.upper(), f_small, W / 2, H * 0.80, col, W * 0.012)
        if a.source:
            d.text((W / 2 - d.textlength(a.source, font=f_small) / 2, H * 0.80 + W * 0.05), a.source, font=f_small, fill=(int(170 * alpha),) * 3)

    N = 99
    for f in range(N):
        t = f / FPS
        if t < 0.9:  # slit
            first = t < 0.5
            det = d1 if first else d2
            prog = ease_out((t if first else t - 0.5) / 0.4) * 0.9 + 0.05
            tilt = 28 if first else -28
            im = crop_detail(art, det[0], det[1], det[2], size)
            frame = Image.new("RGB", size, (0, 0, 0))
            frame.paste(im, (0, 0), slit_mask(size, prog, tilt))
            title_block(frame, min(1.0, max(0.0, (t - 0.2) / 0.3)))
        elif t < 1.1:  # black beat: only the author
            frame = Image.new("RGB", size, (0, 0, 0))
            d = ImageDraw.Draw(frame)
            spaced(d, a.author.upper(), f_small, W / 2, H * 0.80, (235, 235, 235), W * 0.012)
        elif t < 2.9:  # hero with parallax pull-back
            u = (t - 1.1) / 1.8
            k = 1.12 - 0.12 * ease_out(u)                      # camera pull-back
            def zoom(img, s):
                w2, h2 = round(W * s), round(H * s)
                big = img.resize((w2, h2), Image.BILINEAR)
                return big.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            frame = zoom(plate, k).convert("RGBA")
            text = Image.new("RGBA", size, (0, 0, 0, 0))
            d = ImageDraw.Draw(text)
            words = a.phrase.split()
            reveal = int(len(words) * min(1.0, u / 0.35) + 0.999)
            shown = " ".join(words[:reveal])
            if shown:
                d.text((W / 2 - d.textlength(shown, font=f_phrase) / 2, H * 0.20), shown, font=f_phrase, fill=(243, 236, 222, 255))
            ku = u - 0.35
            if ku >= 0:
                kwl = Image.new("RGBA", size, (0, 0, 0, 0))
                kd = ImageDraw.Draw(kwl)
                x = W / 2 - sum(f_kw.getlength(c) for c in a.keyword) / 2
                for c in a.keyword:
                    if ku < 3 / FPS / 1.8:
                        kd.text((x, H * 0.26), c, font=f_kw, fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=accent + (255,))
                    else:
                        kd.text((x, H * 0.26), c, font=f_kw, fill=accent + (255,))
                    x += f_kw.getlength(c)
                # condense horizontally to 78 % of its width
                bbox = kwl.getbbox()
                if bbox:
                    crop = kwl.crop(bbox)
                    crop = crop.resize((max(1, round(crop.width * 0.78)), crop.height), Image.LANCZOS)
                    text.alpha_composite(crop, (round(W / 2 - crop.width / 2), bbox[1]))
                    for e, delay in ((1.06, 0.06), (1.12, 0.12)):  # outline echoes
                        if ku > delay:
                            fade = max(0.0, 1 - (ku - delay) / 0.25)
                            ec = crop.resize((round(crop.width * e), round(crop.height * e)), Image.LANCZOS)
                            ghost = Image.new("RGBA", ec.size, (0, 0, 0, 0))
                            edge = ec.filter(ImageFilter.FIND_EDGES).getchannel("A").point(lambda v: int(v * 0.6 * fade))
                            ghost.paste(Image.new("RGBA", ec.size, accent + (255,)), (0, 0), edge)
                            text.alpha_composite(ghost, (round(W / 2 - ec.width / 2), bbox[1] - (ec.height - crop.height) // 2))
            frame.alpha_composite(zoom(text, k * 1.02))
            frame.alpha_composite(zoom(subject, k * 1.05))
            frame = frame.convert("RGB")
            if t < 1.1 + 4 / FPS:                               # white flash decaying over 4 frames
                fl = 1 - (t - 1.1) / (4 / FPS)
                frame = Image.blend(frame, Image.new("RGB", size, (255, 255, 255)), max(0.0, fl))
        else:  # three 4-frame cuts, each a different move
            idx = int((t - 2.9) / (4 / FPS))
            local = ((t - 2.9) % (4 / FPS)) / (4 / FPS)
            if idx == 0:
                frame = crop_detail(art, 0.5, 0.45, 1.3 + 0.25 * local, size)           # push
            elif idx == 1:
                frame = crop_detail(art, 0.35 + 0.3 * local, 0.5, 1.6, size)            # pan
            else:
                frame = crop_detail(art, 0.5, 0.25 + 0.4 * local, 1.5, size)            # tilt
        frame.save(out / f"f_{f:04d}.png")
    print(f"{N} frames in {out}")
    if a.video:
        if not shutil.which("ffmpeg"):
            sys.exit("ffmpeg not found")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(out / "f_%04d.png"), "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "17", a.video], check=True)
        print("video:", a.video)
    print("Review: contact sheet of every third frame, and a frame-by-frame strip of the keyword hit (outline 3 frames -> fill -> echoes).")


if __name__ == "__main__":
    main()
