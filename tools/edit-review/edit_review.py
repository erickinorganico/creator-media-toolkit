#!/usr/bin/env python3
"""Review helpers for an exported edit: contact sheet, cut strips, and a measurement report.

Needs ffmpeg and ffprobe on PATH (or --ffmpeg / --ffprobe, or the FFMPEG / FFPROBE
environment variables) and Pillow. Python 3.10+. Nothing is uploaded and no media is modified.

Subcommands
  sheet   VIDEO  contact sheet with timecodes (tiles evenly spread, or --at times)
  strip   VIDEO  consecutive frames around each cut time (find pops, flashes, black frames)
  report  VIDEO  loudness, true peak, channel peaks, silences, black and frozen spans, stream facts

The report lists CANDIDATES. A detector never proves a defect: open the frames and listen
before you call a black span, a silence or a freeze a failure.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    Image = None


# --------------------------------------------------------------------------- helpers
def find_tool(name: str, explicit: str | None) -> str:
    candidate = explicit or os.environ.get(name.upper()) or shutil.which(name)
    if not candidate:
        raise SystemExit(f"{name} not found. Install FFmpeg or pass --{name} PATH.")
    return candidate


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(ffprobe: str, video: Path) -> dict:
    result = run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)])
    if result.returncode:
        raise SystemExit(f"ffprobe failed on {video}:\n{result.stderr[-800:]}")
    return json.loads(result.stdout)


def fraction(text: str | None) -> float:
    if not text or "/" not in text:
        return float(text or 0)
    num, den = text.split("/")
    return float(num) / float(den) if float(den) else 0.0


def duration_of(info: dict) -> float:
    fmt = float(info.get("format", {}).get("duration") or 0)
    if fmt:
        return fmt
    return max((float(s.get("duration") or 0) for s in info.get("streams", [])), default=0.0)


def parse_time(text: str) -> float:
    """Seconds, mm:ss or hh:mm:ss(.ms)."""
    parts = text.strip().split(":")
    total = 0.0
    for part in parts:
        total = total * 60 + float(part)
    return total


def timecode(seconds: float) -> str:
    minutes, sec = divmod(max(seconds, 0.0), 60)
    hours, minutes = divmod(int(minutes), 60)
    return f"{hours:d}:{minutes:02d}:{sec:06.3f}" if hours else f"{minutes:02d}:{sec:06.3f}"


def font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def grab_frame(ffmpeg: str, video: Path, at: float, out: Path, width: int) -> bool:
    cmd = [ffmpeg, "-v", "error", "-y", "-ss", f"{max(at, 0):.3f}", "-i", str(video), "-frames:v", "1",
           "-vf", f"scale={width}:-2", str(out)]
    return run(cmd).returncode == 0 and out.exists()


def label_tile(image: "Image.Image", text: str) -> "Image.Image":
    draw = ImageDraw.Draw(image)
    f = font(max(12, image.width // 22))
    box = draw.textbbox((0, 0), text, font=f)
    w, h = box[2] - box[0] + 10, box[3] - box[1] + 8
    draw.rectangle((0, 0, w, h), fill=(0, 0, 0))
    draw.text((5, 2), text, fill=(255, 255, 255), font=f)
    return image


def assemble(tiles: list["Image.Image"], cols: int, gap: int = 6) -> "Image.Image":
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + gap) + gap, rows * (th + gap) + gap), (24, 24, 24))
    for n, tile in enumerate(tiles):
        sheet.paste(tile, (gap + (n % cols) * (tw + gap), gap + (n // cols) * (th + gap)))
    return sheet


def need_pillow() -> None:
    if Image is None:
        raise SystemExit("Pillow is required for sheet/strip: pip install pillow")


# --------------------------------------------------------------------------- sheet
def cmd_sheet(args) -> int:
    need_pillow()
    ffmpeg, ffprobe = find_tool("ffmpeg", args.ffmpeg), find_tool("ffprobe", args.ffprobe)
    video = Path(args.video)
    info = probe(ffprobe, video)
    dur = duration_of(info)
    if args.at:
        times = [parse_time(t) for t in args.at.split(",")]
    else:
        cols, rows = (int(x) for x in args.tiles.lower().split("x"))
        count = cols * rows
        # centre of each equal slice, so the first and last tiles are not the black edge frames
        times = [dur * (i + 0.5) / count for i in range(count)]
    cols = int(args.tiles.lower().split("x")[0])
    tiles = []
    with tempfile.TemporaryDirectory(prefix="edit-review-") as tmp:
        for n, t in enumerate(times):
            path = Path(tmp) / f"{n:04d}.png"
            if not grab_frame(ffmpeg, video, min(t, max(dur - 0.05, 0)), path, args.tile_width):
                print(f"warning: no frame at {t:.3f}s", file=sys.stderr)
                continue
            tiles.append(label_tile(Image.open(path).convert("RGB"), timecode(t)))
    if not tiles:
        raise SystemExit("No frames could be extracted.")
    out = Path(args.out or video.with_suffix("").as_posix() + "_sheet.png")
    assemble(tiles, cols).save(out)
    print(json.dumps({"sheet": str(out), "tiles": len(tiles), "duration_s": round(dur, 3)}))
    return 0


# --------------------------------------------------------------------------- strip
def cmd_strip(args) -> int:
    need_pillow()
    ffmpeg, ffprobe = find_tool("ffmpeg", args.ffmpeg), find_tool("ffprobe", args.ffprobe)
    video = Path(args.video)
    info = probe(ffprobe, video)
    vstream = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    if not vstream:
        raise SystemExit("No video stream.")
    fps = fraction(vstream.get("avg_frame_rate")) or fraction(vstream.get("r_frame_rate")) or 30.0
    dur = duration_of(info)
    cuts = [parse_time(t) for t in args.cuts.split(",")]
    out_base = Path(args.out or video.with_suffix("").as_posix() + "_strip")
    written = []
    for index, cut in enumerate(cuts, 1):
        tiles = []
        with tempfile.TemporaryDirectory(prefix="edit-review-") as tmp:
            for k in range(-args.before, args.after + 1):
                t = cut + k / fps
                if t < 0 or t > dur:
                    continue
                path = Path(tmp) / f"{k + 100:04d}.png"
                # an accurate seek returns the first frame at or after the requested time, so aim half a
                # frame early to land on the frame whose timestamp is nearest to `t`
                if grab_frame(ffmpeg, video, t - 0.5 / fps, path, args.tile_width):
                    tiles.append(label_tile(Image.open(path).convert("RGB"), f"{k:+d}  {timecode(t)}"))
        if not tiles:
            continue
        target = out_base.parent / f"{out_base.name}_{index:02d}_{cut:.2f}s.png"
        assemble(tiles, args.cols).save(target)
        written.append(str(target))
    print(json.dumps({"strips": written, "fps": round(fps, 3), "frames_each_side": [args.before, args.after]}))
    return 0 if written else 1


# --------------------------------------------------------------------------- report
def ffmpeg_filter_stderr(ffmpeg: str, video: Path, vf: str | None, af: str | None) -> str:
    cmd = [ffmpeg, "-hide_banner", "-nostats", "-i", str(video)]
    if vf:
        cmd += ["-vf", vf, "-an"]
    if af:
        cmd += ["-af", af, "-vn"]
    cmd += ["-f", "null", "-"]
    return run(cmd).stderr


def spans(text: str, start_key: str, end_key: str) -> list[list[float]]:
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*([\d.]+)", text)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*([\d.]+)", text)]
    return [[s, e] for s, e in zip(starts, ends)] + [[s, None] for s in starts[len(ends):]]


def cmd_report(args) -> int:
    ffmpeg, ffprobe = find_tool("ffmpeg", args.ffmpeg), find_tool("ffprobe", args.ffprobe)
    video = Path(args.video)
    info = probe(ffprobe, video)
    streams = info["streams"]
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    report: dict = {
        "file": str(video),
        "duration_s": round(duration_of(info), 3),
        "video": None if not v else {
            "codec": v.get("codec_name"), "size": f"{v.get('width')}x{v.get('height')}",
            "fps_avg": round(fraction(v.get("avg_frame_rate")), 3), "fps_nominal": round(fraction(v.get("r_frame_rate")), 3),
            "pix_fmt": v.get("pix_fmt"), "color_space": v.get("color_space"), "color_transfer": v.get("color_transfer"),
            "variable_frame_rate_suspected": abs(fraction(v.get("avg_frame_rate")) - fraction(v.get("r_frame_rate"))) > 0.05,
        },
        "audio": None if not a else {
            "codec": a.get("codec_name"), "sample_rate": a.get("sample_rate"), "channels": a.get("channels"),
        },
        "notes": [],
    }
    if report["video"] and report["video"]["variable_frame_rate_suspected"]:
        report["notes"].append("Average and nominal frame rate differ: probably variable frame rate (phone/screen capture). Conform before editing.")

    if a:
        text = ffmpeg_filter_stderr(ffmpeg, video, None, "ebur128=peak=true")
        summary = text[text.rfind("Summary:"):] if "Summary:" in text else ""
        def grab(pattern: str):
            m = re.search(pattern, summary)
            return float(m.group(1)) if m else None
        report["loudness"] = {
            "integrated_lufs": grab(r"I:\s+(-?[\d.]+) LUFS"),
            "loudness_range_lu": grab(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak_dbtp": grab(r"Peak:\s+(-?[\d.]+) dBFS"),
            "note": "Measured on the file's own channel layout. A mono file reads about 3 dB lower than the same signal as stereo.",
        }
        text = ffmpeg_filter_stderr(
            ffmpeg, video, None, "astats=measure_perchannel=Peak_level+Peak_count:measure_overall=none")
        peaks = [float(x) for x in re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", text) if x != "-inf"]
        report["channel_peaks_dbfs"] = peaks
        if peaks and max(peaks) >= -0.1:
            report["notes"].append("A channel peaks at or above -0.1 dBFS: check for clipping in that channel before any downmix.")
        tp = report["loudness"]["true_peak_dbtp"]
        if tp is not None and args.max_true_peak is not None and tp > args.max_true_peak:
            report["notes"].append(f"True peak {tp} dBTP is above the {args.max_true_peak} dBTP ceiling.")
        lufs = report["loudness"]["integrated_lufs"]
        if lufs is not None and args.target_lufs is not None and abs(lufs - args.target_lufs) > args.lufs_tolerance:
            report["notes"].append(f"Integrated {lufs} LUFS is more than {args.lufs_tolerance} LU from the {args.target_lufs} target.")
        text = ffmpeg_filter_stderr(ffmpeg, video, None, f"silencedetect=noise={args.silence_db}dB:d={args.min_silence}")
        report["silences"] = [{"start": s, "end": e, "duration": None if e is None else round(e - s, 3)}
                              for s, e in spans(text, "silence_start", "silence_end")]
        report["silence_params"] = {"noise_db": args.silence_db, "min_silence_s": args.min_silence}
    else:
        report["notes"].append("No audio stream.")

    if v:
        text = ffmpeg_filter_stderr(ffmpeg, video, f"blackdetect=d={args.min_black}:pic_th=0.98", None)
        report["black_spans"] = [{"start": s, "end": e} for s, e in spans(text, "black_start", "black_end")]
        text = ffmpeg_filter_stderr(ffmpeg, video, f"freezedetect=n=-60dB:d={args.min_freeze}", None)
        starts = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", text)]
        ends = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", text)]
        report["frozen_spans"] = [{"start": s, "end": (ends[i] if i < len(ends) else None)} for i, s in enumerate(starts)]
        if report["black_spans"]:
            report["notes"].append("Black spans are candidates: an intentional beat is fine, a one-frame flash at a cut is not. Look at them with `strip`.")
        if report["frozen_spans"]:
            report["notes"].append("Frozen spans are candidates: a held title is fine, a stuck insert is not.")

    out = json.dumps(report, indent=2)
    if args.json_out:
        Path(args.json_out).write_text(out + "\n", encoding="utf-8")
    print(out)
    return 0


# --------------------------------------------------------------------------- cli
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ffmpeg", help="path to ffmpeg (default: PATH or $FFMPEG)")
    p.add_argument("--ffprobe", help="path to ffprobe (default: PATH or $FFPROBE)")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("sheet", help="contact sheet with timecodes")
    s.add_argument("video")
    s.add_argument("--tiles", default="4x3", help="COLSxROWS (default 4x3)")
    s.add_argument("--at", help="comma-separated times (seconds, mm:ss) instead of evenly spread tiles")
    s.add_argument("--tile-width", type=int, default=360)
    s.add_argument("-o", "--out", help="output PNG (default: <video>_sheet.png)")
    s.set_defaults(func=cmd_sheet)

    t = sub.add_parser("strip", help="consecutive frames around cut times")
    t.add_argument("video")
    t.add_argument("--cuts", required=True, help="comma-separated cut times in the exported file")
    t.add_argument("--before", type=int, default=5, help="frames before the cut (default 5)")
    t.add_argument("--after", type=int, default=5, help="frames after the cut (default 5)")
    t.add_argument("--cols", type=int, default=6)
    t.add_argument("--tile-width", type=int, default=240)
    t.add_argument("-o", "--out", help="output prefix (default: <video>_strip)")
    t.set_defaults(func=cmd_strip)

    r = sub.add_parser("report", help="loudness, peaks, silences, black and frozen spans (JSON)")
    r.add_argument("video")
    r.add_argument("--silence-db", type=float, default=-35.0, help="silence threshold in dBFS (default -35; quiet rooms -40 to -45)")
    r.add_argument("--min-silence", type=float, default=0.5, help="shortest silence to list, seconds (default 0.5)")
    r.add_argument("--min-black", type=float, default=0.04, help="shortest black span, seconds (default 0.04, about one frame)")
    r.add_argument("--min-freeze", type=float, default=1.0, help="shortest frozen span, seconds (default 1.0)")
    r.add_argument("--target-lufs", type=float, help="warn when integrated loudness is farther than the tolerance from this")
    r.add_argument("--lufs-tolerance", type=float, default=1.0)
    r.add_argument("--max-true-peak", type=float, help="warn when true peak exceeds this dBTP")
    r.add_argument("--json-out", help="also write the report here")
    r.set_defaults(func=cmd_report)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
