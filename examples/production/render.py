"""Render four editable production examples with local tools."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import wave

from PIL import Image

ROOT = Path(__file__).resolve().parent
FPS = 12
BRICK_FPS = 24      # brickfilm: 24 fps delivery, animation on twos (12 distinct pictures per second)
BEAT = 5
RATE = 24000
FORMATS = {
    "vertical-essay": "essay", "brickfilm": "brickfilm",
    "what-if": "what-if", "educational-cartoon": "cartoon",
}


def brick_sound(path, cues, duration, seed=5):
    """Placeholder sound pass built from the animation's own events (cues.json written by scene.py).

    Everything is synthesized so the example needs no audio files.  For a real production replace
    each cue with a recorded effect (see skills/lego-cinematic-finishing): one sound per visible
    event, pitch and level varied a little, nothing louder than the voice.
    """
    rnd = random.Random(seed)
    total = int(duration * RATE)
    buf = [0.0] * total

    def at(frame):                        # frame f of a 24 fps animation sits at (f - 1) / 24 s
        return int((frame - 1) / BRICK_FPS * RATE)

    def add(start, samples, gain):
        for i, v in enumerate(samples):
            if 0 <= start + i < total:
                buf[start + i] += v * gain

    def click(pitch=1.0):                 # two short decaying partials plus a 6 ms noise tick
        n = int(0.09 * RATE)
        return [(math.sin(2*math.pi*2400*pitch*i/RATE) * 0.6 + math.sin(2*math.pi*3700*pitch*i/RATE) * 0.3)
                * math.exp(-i / (0.012 * RATE)) + (rnd.uniform(-1, 1) * math.exp(-i / (0.002 * RATE)) * 0.5)
                for i in range(n)]

    def thump(freq, length):
        n = int(length * RATE)
        return [math.sin(2*math.pi*freq*i/RATE * (1 - 0.3*i/n)) * math.exp(-i / (0.35 * n)) for i in range(n)]

    def whoosh(length):                   # noise through a one-pole low-pass whose cutoff rises then falls
        n = int(length * RATE)
        out, y = [], 0.0
        for i in range(n):
            u = i / n
            a = 0.02 + 0.30 * math.sin(math.pi * u) ** 2
            y += a * (rnd.uniform(-1, 1) - y)
            out.append(y * math.sin(math.pi * u) ** 1.5)
        return out

    # room tone: very low noise under everything, faded in over 0.4 s
    y = 0.0
    for i in range(total):
        y += 0.01 * (rnd.uniform(-1, 1) - y)
        buf[i] += y * 0.35 * min(1.0, i / (0.4 * RATE))
    for frame in cues["steps"]:           # one soft tick per foot contact, never identical twice
        add(at(frame), [v * 0.5 for v in thump(rnd.uniform(160, 220), 0.06)], rnd.uniform(0.30, 0.42))
        add(at(frame), click(rnd.uniform(0.9, 1.1))[: int(0.03 * RATE)], rnd.uniform(0.10, 0.18))
    slide0, slide1 = cues["bridge_slide"]
    add(at(slide0), whoosh((slide1 - slide0) / BRICK_FPS), 0.28)
    seat = cues["bridge_seat"]
    add(at(seat), thump(95, 0.22), 0.55)                   # the plate lands
    for k, offset in enumerate((0, 2, 4, 6, 8, 12)):       # a cascade of clicks as the studs seat
        add(at(seat + offset), click(rnd.uniform(0.85, 1.2)), 0.5 - 0.05 * k)
    add(at(cues["landing"]), thump(140, 0.12), 0.45)       # the hop on the far platform
    peak = max(abs(v) for v in buf) or 1.0
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(b"".join(struct.pack("<h", int(32767 * 0.85 * v / peak)) for v in buf))


def stamp(time):
    return f"00:{time // 60:02}:{time % 60:02},000"


def render(args):
    source = (args.project or ROOT / args.format / "project.json").resolve()
    project = json.loads(source.read_text(encoding="utf-8"))
    if args.format != 'brickfilm':
        if project['format'] != FORMATS[args.format]:
            raise ValueError('Project format does not match the selected recipe.')
        from vertical_render import render as render_vertical
        return render_vertical(args, project)
    if project["format"] != FORMATS[args.format] or len(project["beats"]) != 4:
        raise ValueError("The selected recipe needs exactly four beats and its matching format.")
    if any(not isinstance(pair, list) or len(pair) != 2 or
           any(not isinstance(line, str) or not line.strip() for line in pair)
           for pair in project["beats"]):
        raise ValueError("Each beat must be [narration, on-screen headline].")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("Install FFmpeg and add it to PATH.")
    target = args.output.resolve()
    target.mkdir(parents=True, exist_ok=True)
    captions = "\n".join(
        f"{i+1}\n{stamp(i*BEAT)} --> {stamp((i+1)*BEAT)}\n{lines[0]}\n"
        for i, lines in enumerate(project["beats"]))
    (target / "captions.srt").write_text(captions, encoding="utf-8")
    blender = shutil.which(args.blender) or args.blender
    subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                    "--python", str(ROOT / "brickfilm" / "scene.py"), "--", str(target),
                    "--quality", args.quality, "--engine", args.engine], check=True)
    cues = json.loads((target / "cues.json").read_text(encoding="utf-8"))
    brick_sound(target / "sound.wav", cues, 4 * BEAT)
    audio = ["-i", "sound.wav"]
    audio_mix = []
    if args.voice:
        audio += ["-i", str(args.voice.resolve())]
        audio_mix = ["-filter_complex", "[1:a]volume=0.35[fx];[2:a]apad[voice];[fx][voice]amix=inputs=2:duration=first:normalize=0[mix]",
                     "-map", "0:v", "-map", "[mix]"]
    else:
        # delivery loudness for a mix of effects only; with a voice the voice sets the level instead
        audio_mix = ["-af", "acompressor=threshold=-30dB:ratio=4:attack=3:release=120:makeup=6,loudnorm=I=-14:TP=-3:LRA=11", "-map", "0:v", "-map", "1:a"]
    frames = sorted((target / "frames").glob("*.png"))
    if not frames:
        raise RuntimeError("Blender produced no frames.")
    lines = []
    for path in frames:
        lines += [f"file 'frames/{path.name}'", f"duration {1 / FPS:.6f}"]
    lines.append(f"file 'frames/{frames[-1].name}'")
    (target / "frames.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    input_video = ["-f", "concat", "-safe", "0", "-i", "frames.txt"]
    # 2.39:1 picture on a 16:9 canvas; captions sit in the lower bar; light vignette and grain
    # are added in post so they never touch the render.
    with Image.open(frames[0]) as first:
        width, height = first.size
    canvas_h = round(width * 9 / 16 / 2) * 2
    caption_filter = ["-vf", (f"fps={BRICK_FPS},vignette=angle=PI/5:mode=forward,noise=alls=3:allf=t,"
                              f"pad={width}:{canvas_h}:0:{(canvas_h - height) // 2}:black,"
                              f"subtitles=captions.srt:original_size={width}x{canvas_h}:"
                              f"force_style='FontSize=18,MarginV=14,Outline=1,Shadow=0,Alignment=2'")]
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *input_video, *audio,
               *audio_mix, *caption_filter, "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-movflags", "+faststart", "-t", str(4*BEAT), "video.mp4"]
    subprocess.run(command, cwd=target, check=True)
    print(target / "video.mp4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("format", choices=FORMATS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--voice", type=Path, help="Optional voice WAV pre-timed to the project timeline.")
    parser.add_argument('--voice-dir', type=Path, help='One PCM WAV per line ID; measured line lengths, estimated word positions.')
    parser.add_argument('--draft', action='store_true', help='Vertical draft: 480x854 at 12 fps; final: 1080x1920 at 30 fps.')
    parser.add_argument("--blender", default="blender", help="Blender executable for the brickfilm.")
    parser.add_argument("--quality", choices=("draft", "standard", "final"), default="draft",
                        help="Brickfilm render preset: draft 640x268 8 spp, standard 1280x536 32 spp, final 1920x804 100 spp.")
    parser.add_argument("--engine", default="CYCLES", help="Brickfilm engine: CYCLES (CPU or GPU) or EEVEE (needs a GPU).")
    render(parser.parse_args())


if __name__ == "__main__":
    main()
