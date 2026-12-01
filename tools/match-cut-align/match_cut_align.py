#!/usr/bin/env python3
"""Align a series of pictures on the same motif (a circle or a face) for a literal graphic match cut.

Every output frame has the motif at the same point and the same size (circles) or the eyes at the
same point and a non-shrinking eye distance (faces). The rest of the frame is filled with the
picture's own border colour, never a blurred copy, and the pasted picture gets a feathered edge.

Needs Python 3.10+, Pillow, numpy. OpenCV (`pip install opencv-python-headless`) is OPTIONAL and only
used by `detect`; without it write the geometry file by hand (format below) or with any picker.

geometry file (JSON), numbers are fractions of the picture so it survives resizing:
  {"clock1.jpg": {"kind": "circle", "c": [cx/w, cy/h, r/w]},
   "man3.jpg":   {"kind": "face",   "eyes": [[lx/w, ly/h], [rx/w, ry/h]]}}

Workflow
  1. detect   find circles (Hough) or eyes (Haar) and draw them on a contact sheet. LOOK at the sheet.
  2. render   write numbered frames, one per picture x frames-per-image, all aligned.
  3. strip    one contact strip of the whole series to check drift and literalness.
  4. timing   spread the series so the last picture lands on the key word.

Examples
  python match_cut_align.py detect --mode circle clocks/*.jpg --out geo.json --debug detect.jpg
  python match_cut_align.py render --geo geo.json --mode circle --out frames --per-image 3 --video cut.mp4
  python match_cut_align.py render --geo geo.json --mode face --iod-start 150 --iod-end 260 --out frames
  python match_cut_align.py strip frames --out strip.jpg
  python match_cut_align.py timing --start 12.4 --end 14.9 --n 11 --fps 30
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

CASCADE_URL = "https://raw.githubusercontent.com/opencv/opencv/4.x/data/haarcascades/"
DUO = {  # (shadow, mid, highlight)
    "yellow": ((20, 14, 0), (238, 196, 28), (255, 246, 190)),
    "green": ((0, 16, 10), (40, 190, 110), (214, 255, 226)),
    "blue": ((2, 6, 30), (40, 96, 230), (206, 226, 255)),
    "sepia": ((22, 10, 2), (206, 138, 62), (255, 236, 204)),
    "cyan": ((0, 14, 22), (40, 180, 210), (220, 250, 255)),
    "mono": ((6, 6, 6), (140, 138, 134), (250, 248, 244)),
    "violet": ((12, 4, 26), (140, 90, 220), (236, 222, 255)),
}


def need_cv2():
    try:
        import cv2  # noqa: F401
        return cv2
    except ImportError:
        sys.exit("OpenCV is not installed. Either `pip install opencv-python-headless`, or write the geometry "
                 "file by hand (see --help) and skip `detect`.")


def get_cascade(name: str, cascade_dir: str | None, download: bool) -> str:
    cv2 = need_cv2()
    dirs = [cascade_dir] if cascade_dir else []
    if hasattr(cv2, "data"):
        dirs.append(cv2.data.haarcascades)
    for d in dirs:
        if d and (Path(d) / name).exists():
            return str(Path(d) / name)
    target = Path(cascade_dir or ".") / name
    if download:
        target.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(CASCADE_URL + name, target)
        return str(target)
    sys.exit(f"{name} not found. Pass --cascade-dir DIR, or --download-cascades to fetch it from the OpenCV repository.")


# ---------------- detect ----------------

def detect_circle(path: Path, rmin: float, rmax: float):
    cv2 = need_cv2()
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = 400 / max(w, h)
    small = cv2.resize(np.asarray(img), None, fx=s, fy=s)
    gray = cv2.medianBlur(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY), 5)
    side = max(small.shape[:2])
    found = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT_ALT, 1.5, minDist=200, param1=200, param2=0.9,
                             minRadius=int(rmin * side), maxRadius=int(rmax * side))
    if found is None:
        return None
    x, y, r = max(found[0], key=lambda v: v[2])
    return {"kind": "circle", "c": [float(x / s / w), float(y / s / h), float(r / s / w)]}


def detect_face(path: Path, face_xml: str, eye_xml: str):
    """One frontal face with two eyes, or None. Skip pictures with 0 or more than 1 face."""
    cv2 = need_cv2()
    fc, ec = cv2.CascadeClassifier(face_xml), cv2.CascadeClassifier(eye_xml)
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = 900 / max(w, h)
    gray = cv2.cvtColor(cv2.resize(np.asarray(img), None, fx=s, fy=s), cv2.COLOR_RGB2GRAY)
    faces = sorted(fc.detectMultiScale(gray, 1.08, 6, minSize=(110, 110)), key=lambda r: -r[2])
    if len(faces) != 1 and not (len(faces) > 1 and faces[0][2] > 1.6 * faces[1][2]):
        return None
    x, y, fw, fh = faces[0]
    k = 400 / fw
    roi = cv2.resize(gray[y: y + int(fh * 0.62), x: x + fw], None, fx=k, fy=k)
    eyes = [(ex + ew / 2, ey + eh / 2) for ex, ey, ew, eh in ec.detectMultiScale(roi, 1.05, 6, minSize=(50, 50), maxSize=(150, 150))
            if ey + eh / 2 > 60]
    best = None
    for p in eyes:
        for q in eyes:
            if p[0] < q[0] - 90 and abs(p[1] - q[1]) < 40:
                score = abs(p[1] - q[1]) + abs((q[0] - p[0]) - 190) * 0.3
                if best is None or score < best[0]:
                    best = (score, p, q)
    if not best:
        return None
    _, p, q = best
    pt = lambda a: [float((x + a[0] / k) / s / w), float((y + a[1] / k) / s / h)]
    return {"kind": "face", "eyes": [pt(p), pt(q)]}


def draw_geo(img: Image.Image, g: dict) -> Image.Image:
    img = img.copy()
    d = ImageDraw.Draw(img)
    r0 = max(img.size) // 60
    for p in g.get("eyes", []):
        x, y = p[0] * img.width, p[1] * img.height
        d.ellipse((x - r0, y - r0, x + r0, y + r0), outline=(255, 230, 0), width=max(3, r0 // 3))
    if "c" in g:
        x, y, r = g["c"][0] * img.width, g["c"][1] * img.height, g["c"][2] * img.width
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 230, 0), width=max(3, r0 // 3))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 230, 0))
    return img


def cmd_detect(a):
    geo, rejected = {}, []
    face_xml = eye_xml = None
    if a.mode == "face":
        face_xml = get_cascade("haarcascade_frontalface_default.xml", a.cascade_dir, a.download_cascades)
        eye_xml = get_cascade("haarcascade_eye.xml", a.cascade_dir, a.download_cascades)
    for f in a.images:
        p = Path(f)
        g = detect_circle(p, a.rmin, a.rmax) if a.mode == "circle" else detect_face(p, face_xml, eye_xml)
        (geo.__setitem__(str(p), g) if g else rejected.append(str(p)))
    Path(a.out).write_text(json.dumps(geo, indent=1))
    print(f"{len(geo)} detected, {len(rejected)} rejected -> {a.out}")
    for r in rejected:
        print("  no motif:", r)
    if a.debug and geo:
        tiles = []
        for name, g in geo.items():
            im = draw_geo(Image.open(name).convert("RGB"), g)
            im.thumbnail((200, 240))
            tiles.append(im)
        cols = min(8, len(tiles))
        rows = -(-len(tiles) // cols)
        sheet = Image.new("RGB", (cols * 204, rows * 244), (10, 10, 10))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 204 + 2, (i // cols) * 244 + 2))
        sheet.save(a.debug, quality=88)
        print("contact sheet with detections:", a.debug, "- look at it: reject wrong circles/eyes before rendering")


# ---------------- render ----------------

def border_color(im: Image.Image) -> tuple[int, int, int]:
    e = np.asarray(im.resize((64, 64)))
    ring = np.concatenate([e[:3].reshape(-1, 3), e[-3:].reshape(-1, 3), e[:, :3].reshape(-1, 3), e[:, -3:].reshape(-1, 3)])
    return tuple(int(v) for v in np.median(ring, 0))  # type: ignore[return-value]


def place(im: Image.Image, scale: float, mx: float, my: float, tx: float, ty: float, canvas: tuple[int, int]) -> Image.Image:
    """Scale `im`, put its point (mx,my) at (tx,ty); the rest is the picture's own border colour."""
    W, H = canvas
    sm = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    bg = Image.new("RGB", canvas, border_color(im))
    px, py = round(tx - mx * scale), round(ty - my * scale)
    f = 40
    m = Image.new("L", sm.size, 0)
    ImageDraw.Draw(m).rectangle((f, f, sm.width - f, sm.height - f), fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(f / 2.2))).copy()
    if px <= 0:
        m[:, : f * 2] = 255
    if px + sm.width >= W:
        m[:, -f * 2:] = 255
    if py <= 0:
        m[: f * 2, :] = 255
    if py + sm.height >= H:
        m[-f * 2:, :] = 255
    bg.paste(sm, (px, py), Image.fromarray(m))
    return bg


def tint(im: Image.Image, name: str | None) -> Image.Image:
    if not name:
        return im
    k, m, w = DUO[name]
    return ImageOps.colorize(ImageOps.autocontrast(im.convert("L"), cutoff=(1, 1)), k, w, mid=m)


def min_iod(im: Image.Image, g: dict, cx: float, cy: float, canvas) -> float:
    """Smallest eye distance (px on the canvas) at which the picture still covers the whole frame."""
    W, H = canvas
    (ax, ay), (bx, by) = [(p[0] * im.width, p[1] * im.height) for p in g["eyes"]]
    d = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    mx, my = (ax + bx) / 2, (ay + by) / 2
    need = max(cx / mx, (W - cx) / (im.width - mx), cy / my, (H - cy) / (im.height - my))
    return d * need


def cmd_render(a):
    geo = json.loads(Path(a.geo).read_text())
    canvas = tuple(int(v) for v in a.canvas.lower().split("x"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("frame_*.png"):
        old.unlink()
    names = [n for n, g in geo.items() if g["kind"] == a.mode]
    if not names:
        sys.exit(f"no entries of kind {a.mode} in {a.geo}")
    if a.mode == "circle":
        cx, cy = (float(v) for v in (a.center or "540,800").split(","))
        R = a.radius
        series = []
        for n in names:
            im = Image.open(n).convert("RGB")
            c = geo[n]["c"]
            mx, my, r = c[0] * im.width, c[1] * im.height, c[2] * im.width
            fr = place(im, R / r, mx, my, cx, cy, canvas)
            if a.spot:  # darken outside the circle so the photo rectangle never shows
                yy, xx = np.mgrid[0: canvas[1], 0: canvas[0]]
                d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
                v = np.clip(1 - (d - R * 1.15) / (R * 0.9), 0, 1) ** 1.5 * 0.95 + 0.03
                fr = Image.fromarray((np.asarray(fr) * v[..., None]).astype(np.uint8))
            series.append(tint(fr, a.tint))
    else:
        ex, ey = (float(v) for v in (a.eye_center or "540,740").split(","))
        items = []
        for n in names:
            im = Image.open(n).convert("RGB")
            items.append((n, im, min_iod(im, geo[n], ex, ey, canvas)))
        if a.order == "iod":
            items.sort(key=lambda t: t[2])
        k = len(items)
        series, prev = [], 0.0
        for i, (n, im, lo) in enumerate(items):
            ramp = a.iod_start + (a.iod_end - a.iod_start) * (i / max(1, k - 1))
            iod = max(ramp, prev, lo)  # the face never shrinks and the painting always fills the frame
            prev = iod
            (ax, ay), (bx, by) = [(p[0] * im.width, p[1] * im.height) for p in geo[n]["eyes"]]
            d = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
            fr = place(im, iod / d, (ax + bx) / 2, (ay + by) / 2, ex, ey, canvas)
            series.append(tint(fr, a.tint))
            print(f"  {n}: eye distance {iod:.0f}px" + ("  (raised to fill the frame)" if iod > ramp + 1 else ""))
    i = 0
    for fr in series:
        for _ in range(a.per_image):
            fr.save(out / f"frame_{i:04d}.png")
            i += 1
    print(f"{len(series)} pictures x {a.per_image} frames = {i} frames in {out}")
    if a.video:
        if not shutil.which("ffmpeg"):
            sys.exit("ffmpeg not found")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(a.fps), "-i", str(out / "frame_%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", a.video], check=True)
        print("video:", a.video)
    if a.verify and a.mode == "circle":
        cv2 = need_cv2()
        devs = []
        for f in sorted(out.glob("frame_*.png"))[:: a.per_image]:
            g = cv2.medianBlur(cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2GRAY), 5)
            c = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, 1.2, 100, param1=120, param2=40, minRadius=int(a.radius * 0.8), maxRadius=int(a.radius * 1.2))
            if c is not None:
                devs.append(float(np.hypot(c[0][0][0] - cx, c[0][0][1] - cy)))
        if devs:
            print(f"verify: re-detected motif centre is {np.median(devs):.1f}px (median) / {max(devs):.1f}px (max) from the target; "
                  "aim for <= 10px")


# ---------------- strip / timing ----------------

def cmd_strip(a):
    files = sorted(Path(a.frames).glob("frame_*.png"))[:: a.every]
    if not files:
        sys.exit("no frames")
    tw = a.width
    ims = []
    for f in files:
        im = Image.open(f).convert("RGB")
        im.thumbnail((tw, tw * 2))
        ims.append(im)
    th = max(i.height for i in ims)
    cols = min(a.cols, len(ims))
    rows = -(-len(ims) // cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(a.out, quality=88)
    print("strip:", a.out, f"({len(ims)} frames) - check: is every picture the thing the words name, and does the motif stay put?")


def cmd_timing(a):
    step = (a.end - a.start) / a.n
    fpi = max(1, round(step * a.fps))
    print(f"{a.n} pictures between {a.start}s and {a.end}s -> {step:.3f}s each = {step * a.fps:.1f} frames at {a.fps} fps")
    print(f"use --per-image {fpi}" + ("  (outside the 2-4 frame sweet spot: change n or the span)" if not 2 <= fpi <= 4 else ""))
    print("picture start times:", ", ".join(f"{a.start + i * step:.2f}" for i in range(a.n)))
    print("hold the LAST picture 1-2 s and put the key word on its first frame; one shutter click per picture, one low hit on the last.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("detect", help="find circles or eyes; writes a geometry file")
    d.add_argument("images", nargs="+")
    d.add_argument("--mode", choices=["circle", "face"], required=True)
    d.add_argument("--out", default="geo.json")
    d.add_argument("--debug", help="contact sheet with the detections drawn")
    d.add_argument("--rmin", type=float, default=0.20, help="min circle radius as a fraction of the longest side")
    d.add_argument("--rmax", type=float, default=0.52)
    d.add_argument("--cascade-dir")
    d.add_argument("--download-cascades", action="store_true")
    d.set_defaults(fn=cmd_detect)

    r = sub.add_parser("render", help="write aligned frames")
    r.add_argument("--geo", required=True)
    r.add_argument("--mode", choices=["circle", "face"], required=True)
    r.add_argument("--out", default="frames")
    r.add_argument("--canvas", default="1080x1920")
    r.add_argument("--center", help="circle centre on the canvas, default 540,800")
    r.add_argument("--radius", type=float, default=390, help="circle radius on the canvas (px)")
    r.add_argument("--spot", action="store_true", help="circle mode: fade the picture to dark outside the circle")
    r.add_argument("--eye-center", help="face mode: midpoint of the eyes on the canvas, default 540,740")
    r.add_argument("--iod-start", type=float, default=150, help="face mode: eye distance of the first picture (px)")
    r.add_argument("--iod-end", type=float, default=260, help="face mode: eye distance of the last picture (px)")
    r.add_argument("--order", choices=["geo", "iod"], default="iod", help="face mode: keep the geometry-file order or sort by fill size")
    r.add_argument("--per-image", type=int, default=3, help="frames per picture (2-4 at 24-30 fps)")
    r.add_argument("--tint", choices=sorted(DUO))
    r.add_argument("--video")
    r.add_argument("--fps", type=int, default=30)
    r.add_argument("--verify", action="store_true", help="circle mode, needs OpenCV: re-detect the circle on the frames")
    r.set_defaults(fn=cmd_render)

    s = sub.add_parser("strip", help="contact strip of the rendered frames")
    s.add_argument("frames")
    s.add_argument("--out", default="strip.jpg")
    s.add_argument("--every", type=int, default=1)
    s.add_argument("--cols", type=int, default=12)
    s.add_argument("--width", type=int, default=120)
    s.set_defaults(fn=cmd_strip)

    t = sub.add_parser("timing", help="spread N pictures between two times")
    t.add_argument("--start", type=float, required=True)
    t.add_argument("--end", type=float, required=True)
    t.add_argument("--n", type=int, required=True)
    t.add_argument("--fps", type=int, default=30)
    t.set_defaults(fn=cmd_timing)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
