"""Render four editable production examples with local tools."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FPS = 12
BEAT = 5
RATE = 24000
FORMATS = {
    "vertical-essay": "essay", "brickfilm": "brickfilm",
    "what-if": "what-if", "educational-cartoon": "cartoon",
}


def font(size):
    return ImageFont.load_default(size=size)


def text_block(draw, text, x, y, width, size, color):
    style = font(size)
    line = ""
    for word in text.split():
        trial = " ".join(part for part in (line, word) if part)
        if line and draw.textlength(trial, font=style) > width:
            draw.text((x, y), line, font=style, fill=color)
            y += size + 5
            line = word
        else:
            line = trial
    draw.text((x, y), line, font=style, fill=color)
    return y + size + 5


def essay(d, beat, p):
    d.rounded_rectangle((36, 230, 444, 476), radius=24, fill="#e5dbc8")
    d.rectangle((52, 307, 428, 414), fill="#243344")
    for x in range(70, 410, 45):
        d.rectangle((x, 350, x + 20, 355), fill="#b5bdc2")
    d.line((54, 309, 426, 309), fill="#ea9d57", width=6)
    if beat == 0:
        d.line((70, 284, 70 + int(p * 340), 284), fill="#326c63", width=5)
    elif beat in (1, 2):
        x = 190 if beat == 1 else 72 + int(p * 245)
        d.rounded_rectangle((x, 316, x + 105, 347), radius=8,
                            fill="#edbd64" if beat == 1 else "#82c8ad")
        d.rectangle((x + 24, 320, x + 56, 339), fill="#243344")
    else:
        x = 60 + int(p * 268)
        d.rectangle((60, 440, 410, 456), fill="#667486")
        d.rectangle((60, 440, x, 456), fill="#326c63")
        text_block(d, "DAY", 60, 420, 140, 16, "#243344")
        text_block(d, "EVENING", 317, 420, 100, 16, "#243344")


def figure(d, x, y, color, lift=0):
    d.ellipse((x-15, y-57, x+15, y-27), fill=color)
    d.line((x, y-27, x, y+16), fill=color, width=5)
    d.line((x-25, y-3, x, y-20, x+26, y-4-lift), fill=color, width=5)
    d.line((x-16, y+39, x, y+16, x+18, y+39), fill=color, width=5)


def what_if(d, beat, p):
    d.rounded_rectangle((35, 230, 445, 488), radius=24, fill="#223759")
    d.line((52, 443, 430, 443), fill="#6880a1", width=3)
    if beat == 0:
        d.ellipse((178, 251, 302, 375), fill="#f2e7cd")
        d.line((240, 312, 240, 268), fill="#172335", width=7)
        d.line((240, 312, 240 + int(18 * min(p * 5, 1)), 285),
               fill="#e28a69", width=5)
    else:
        shift = int(p * 76) if beat == 3 else 0
        figure(d, 125 + shift, 404, "#ffbd82", int(12 * p))
        figure(d, 355 - shift, 404, "#b1dfd3")
        if beat == 1:
            d.ellipse((215, 256, 265, 306), fill="#f0b65f")
            d.line((125, 444, 125 + int(60 * (1-p)), 444), fill="#111d32", width=8)
        elif beat == 2:
            x = 75 + int(p * 150)
            d.ellipse((x, 254, x+122, 319), fill="#7994b7")
            d.ellipse((x+60, 244, x+165, 310), fill="#7994b7")
        else:
            d.polygon(((218, 328), (226, 282), (254, 282), (263, 328)), fill="#f0b65f")
            d.arc((199, 266, 281, 340), 195, 345, fill="white", width=3)


def cartoon(d, beat, p):
    d.rounded_rectangle((35, 230, 445, 491), radius=22, fill="#f1e5ba")
    d.rectangle((324, 340, 430, 446), fill="#527c70")
    d.line((54, 446, 430, 446), fill="#52605c", width=4)
    if beat == 3 or (beat == 2 and p >= 0.7):
        d.polygon(((88, 446), (324, 340), (324, 446)), fill="#e39261")
    x = [70 + int(152*p), 222 + int(51*min(p*3, 1)),
         273-int(210*min(p/0.7, 1)), 63+int(291*p)][beat]
    y = 417 - (int(106 * min(max((x-63)/255, 0), 1)) if beat == 3 else 0)
    d.rounded_rectangle((x, y-20, x+54, y+12), radius=8, fill="#3d5a9a")
    d.ellipse((x+8, y+7, x+27, y+26), fill="#26344c")
    d.ellipse((x+32, y+7, x+51, y+26), fill="#26344c")
    d.ellipse((x+38, y-13, x+47, y-4), fill="#ffcf73")


def frame(project, beat, p):
    image = Image.new("RGB", (480, 854), "#132238")
    d = ImageDraw.Draw(image)
    text_block(d, project["title"], 35, 74, 408, 44, "#f5efdb")
    text_block(d, project["beats"][beat][1], 35, 545, 410, 30, "#b7eadb")
    text_block(d, project["beats"][beat][0], 35, 665, 410, 24, "#f5efdb")
    d.rectangle((35, 804, 445, 809), fill="#414e60")
    d.rectangle((35, 804, 35 + int(410*(beat+p)/4), 809), fill="#ffbe7d")
    {"essay": essay, "what-if": what_if, "cartoon": cartoon}[project["format"]](d, beat, p)
    return image


def sound(path, cues):
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        samples = bytearray()
        for i in range(4 * BEAT * RATE):
            t = i / RATE
            beat = int(t / BEAT)
            tick = t % BEAT
            frequency, decay = cues[beat]
            envelope = max(0, 1-tick/decay)**2
            accent = 0.16 * envelope * (
                math.sin(2*math.pi*frequency*tick) + 0.25*math.sin(2*math.pi*frequency*2.7*tick))
            bed = 0.028 * math.sin(2*math.pi*98*t) * min(t, 1, 4*BEAT-t)
            samples.extend(struct.pack("<h", int(32767*(accent+bed))))
        stream.writeframes(samples)


def stamp(time):
    return f"00:{time // 60:02}:{time % 60:02},000"


def render(args):
    source = (args.project or ROOT / args.format / "project.json").resolve()
    project = json.loads(source.read_text(encoding="utf-8"))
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
    cues = [(330, 0.22), (392, 0.22), (494, 0.22), (523, 0.22)]
    if args.format == "what-if":
        cues[-1] = (660, 0.8)
    sound(target / "sound.wav", cues)
    audio = ["-i", "sound.wav"]
    audio_mix = []
    if args.voice:
        audio += ["-i", str(args.voice.resolve())]
        audio_mix = ["-filter_complex", "[1:a]volume=0.35[fx];[2:a]apad[voice];[fx][voice]amix=inputs=2:duration=first:normalize=0[mix]",
                     "-map", "0:v", "-map", "[mix]"]
    if args.format == "brickfilm":
        blender = shutil.which(args.blender) or args.blender
        subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(ROOT / "brickfilm" / "scene.py"), "--", str(target)], check=True)
        input_video = ["-framerate", str(FPS), "-start_number", "1", "-i", "frames/%04d.png"]
        caption_filter = ["-vf", "subtitles=captions.srt"]
    else:
        input_video = ["-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "480x854",
                       "-framerate", str(FPS), "-i", "pipe:0"]
        caption_filter = []
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *input_video, *audio,
               *audio_mix, *caption_filter, "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-movflags", "+faststart", "-t", str(4*BEAT), "video.mp4"]
    if args.format == "brickfilm":
        subprocess.run(command, cwd=target, check=True)
    else:
        with subprocess.Popen(command, cwd=target, stdin=subprocess.PIPE) as ffmpeg:
            assert ffmpeg.stdin is not None
            for i in range(4 * BEAT * FPS):
                beat, offset = divmod(i, BEAT * FPS)
                ffmpeg.stdin.write(frame(project, beat, offset / (BEAT*FPS-1)).tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait() != 0:
                raise RuntimeError("FFmpeg did not complete the video export.")
    print(target / "video.mp4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("format", choices=FORMATS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--voice", type=Path, help="Optional voice WAV pre-timed to the four beats.")
    parser.add_argument("--blender", default="blender", help="Blender executable for the brickfilm.")
    render(parser.parse_args())


if __name__ == "__main__":
    main()
