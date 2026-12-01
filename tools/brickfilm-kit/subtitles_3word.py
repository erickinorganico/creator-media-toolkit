#!/usr/bin/env python3
"""Make burned-in style subtitles of three words from word timings (ASS file, active word highlighted).

Input JSON: a list of {"word": "...", "start": seconds, "end": seconds} (what a forced aligner or a
transcription with word timestamps gives).  Output: an .ass file that ffmpeg burns with the `ass` filter.

Rules (from an approved brickfilm edit):
  * groups of 3 words; a group also ends at sentence punctuation and at a pause >= 0.35 s;
  * heavy sans font (Montserrat Black if installed), thick dark outline, the word being spoken is
    yellow and 7 % larger; the line sits at a fixed height in the lower third;
  * optional --hide start,end ranges (seconds) where other text must own the screen.

    python subtitles_3word.py words.json subs.ass --width 1920 --height 1080 --font "Montserrat Black"
    ffmpeg -i in.mp4 -vf "ass=subs.ass" -c:a copy out.mp4

Stdlib only.
"""
import argparse
import json
import sys

END_PUNCT = tuple(".?!;:…")


def groups(words, size, pause):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        stop = (len(cur) >= size or w["word"].rstrip().endswith(END_PUNCT) or nxt is None
                or nxt["start"] - w["end"] >= pause)
        if stop:
            out.append(cur)
            cur = []
    return out


def ts(t):
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def hidden(t0, t1, ranges):
    return any(t0 < b and t1 > a for a, b in ranges)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", help="word timing JSON")
    ap.add_argument("output", help=".ass file to write")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--font", default="Montserrat Black", help="font family name known to libass")
    ap.add_argument("--size", type=int, default=54, help="font size in pixels at the given height")
    ap.add_argument("--outline", type=int, default=9)
    ap.add_argument("--y", type=float, default=0.80, help="vertical centre of the line, fraction of the height")
    ap.add_argument("--group", type=int, default=3, help="words per group")
    ap.add_argument("--pause", type=float, default=0.35, help="pause (s) that also ends a group")
    ap.add_argument("--uppercase", action="store_true")
    ap.add_argument("--hide", action="append", default=[], metavar="START,END",
                    help="seconds range with no subtitles; repeatable")
    a = ap.parse_args()

    words = json.load(open(a.words, encoding="utf-8"))
    if not words:
        sys.exit("no words")
    ranges = [tuple(float(x) for x in r.split(",")) for r in a.hide]
    yellow, white = "&H0000D2FF&", "&H00FFFFFF&"            # ASS colours are BGR: this is #FFD200
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {a.width}\nPlayResY: {a.height}\nWrapStyle: 2\n\n"
            "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
            "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,"
            "MarginL,MarginR,MarginV,Encoding\n"
            f"Style: Sub,{a.font},{a.size},{white},{white},&H00101010&,&H00000000&,0,0,0,0,100,100,0,0,1,"
            f"{a.outline},0,5,40,40,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    pos = f"{{\\pos({a.width // 2},{int(a.height * a.y)})}}"
    lines = []
    for g in groups(words, a.group, a.pause):
        for i, w in enumerate(g):
            t0 = w["start"]
            t1 = g[i + 1]["start"] if i + 1 < len(g) else w["end"]
            if t1 <= t0 or hidden(t0, t1, ranges):
                continue
            parts = []
            for j, x in enumerate(g):
                txt = x["word"].strip().upper() if a.uppercase else x["word"].strip()
                if j == i:
                    parts.append(f"{{\\c{yellow}\\fscx107\\fscy107}}{txt}{{\\c{white}\\fscx100\\fscy100}}")
                else:
                    parts.append(txt)
            lines.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{pos}{' '.join(parts)}")
    with open(a.output, "w", encoding="utf-8") as fh:
        fh.write(head + "\n".join(lines) + "\n")
    print(f"{len(lines)} events from {len(words)} words -> {a.output}")


if __name__ == "__main__":
    main()
