#!/usr/bin/env python3
"""Build a timeline.json (and optional captions.srt) from a dialogue.json.

Measures the real duration of each recorded line (PCM WAV, via the standard
library) and lays the lines out one after another with a fixed pause. It never
synthesizes or edits audio. A line whose WAV is missing is reported; with
--estimate it gets a *labelled estimate* from the word count so you can plan
shots before the voices exist (estimates are not measurements).

Lines whose ids share a number and differ by one letter ("07a", "07b") are a
chorus: they start together (two takes played at once).

dialogue.json:
  {"version": "SCRIPT-v1", "pause": 0.15, "tail": 0.3,
   "dedication": {"text": "For P and Q", "seconds": 3.0},      (optional)
   "lines": [{"id": "01", "character": "KID", "text": "...", "path": "audio/01.wav"},
             {"id": "02", "character": "SHOWOFF", "text": "...", "path": "audio/02.wav"},
             {"id": "03", "character": null, "text": "(silent shout)", "silent": true,
              "seconds": 0.8}]}
A "silent" line has no take; it occupies "seconds" and becomes an extra caption.
Optional: a line may carry "start" (seconds) to pin it to a designed time (the cursor
never moves backwards), and the file may carry "total_duration" to fix the episode
length. An "end" key is ignored; the duration comes from the take (or an estimate).
"""
import argparse
import json
import re
import sys
import wave
from pathlib import Path


def wav_seconds(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def words(text):
    return re.findall(r"\S+", text)


def chunks(text, start, end, max_words):
    """Split a line into caption chunks; time is shared by character count."""
    tokens = words(text)
    count = max(1, -(-len(tokens) // max_words))          # ceil
    size = -(-len(tokens) // count)                        # balanced chunks
    groups = [tokens[i:i + size] for i in range(0, len(tokens), size)]
    weights = [max(1, sum(len(t) for t in g) + len(g)) for g in groups]
    total, cursor, out = float(sum(weights)), start, []
    for group, weight in zip(groups, weights):
        span = (end - start) * weight / total
        out.append({"start": round(cursor, 3), "end": round(cursor + span, 3),
                    "text": " ".join(group)})
        cursor += span
    return out


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def build(data, base, estimate, wps, lead, max_line_words, caption_words):
    pause = float(data.get("pause", 0.15))
    tail = float(data.get("tail", 0.3))
    warnings, lines, cursor = [], [], lead
    groups = {}
    for line in data["lines"]:
        m = re.fullmatch(r"(\d+)([a-z]?)", str(line["id"]))
        groups.setdefault(m.group(1) if m else line["id"], []).append(line)
    for key, members in groups.items():
        durations, measured = [], True
        for line in members:
            if line.get("silent"):
                durations.append(float(line.get("seconds", 1.0)))
                continue
            path = base / line.get("path", "")
            if line.get("path") and path.exists():
                durations.append(wav_seconds(path))
            elif estimate:
                durations.append(len(words(line["text"])) / wps)
                measured = False
                warnings.append(f"line {line['id']}: ESTIMATED {durations[-1]:.2f}s (no take)")
            else:
                raise SystemExit(f"missing take for line {line['id']}: {path} "
                                 "(record it or pass --estimate)")
        if "start" in members[0]:                      # designed absolute start (seconds)
            cursor = max(cursor, float(members[0]["start"]))
        span = max(durations)
        for line, dur in zip(members, durations):
            n = len(words(line["text"]))
            if n > max_line_words:
                warnings.append(f"line {line['id']}: {n} words (> {max_line_words}); "
                                "check that one idea per line still holds")
            entry = {"id": line["id"], "character": line.get("character"),
                     "text": line["text"], "silent": bool(line.get("silent")),
                     "path": line.get("path"), "start": round(cursor, 3),
                     "end": round(cursor + dur, 3), "duration": round(dur, 3),
                     "words": n, "measured": measured and not line.get("silent"),
                     "captions": chunks(line["text"], cursor, cursor + dur, caption_words)}
            lines.append(entry)
        cursor += span + pause
    speech_end = cursor - pause + tail
    ded = data.get("dedication")
    total = speech_end + (float(ded["seconds"]) if ded else 0.0)
    if "total_duration" in data:                       # fixed length designed in advance
        total = max(float(data["total_duration"]), total if not ded else 0.0)
    spoken = sum(l["words"] for l in lines if not l["silent"])
    out = {"version": data.get("version"), "pause": pause, "tail": tail,
           "speech_end": round(speech_end, 3),
           "dedication": ({"text": ded["text"], "start": round(speech_end, 3),
                           "end": round(total, 3)} if ded else None),
           "total_duration": round(total, 3), "spoken_words": spoken,
           "words_per_second": round(spoken / speech_end, 2) if speech_end else 0,
           "lines": lines, "warnings": warnings}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dialogue", type=Path, help="dialogue.json")
    ap.add_argument("--base", type=Path, help="folder that line paths are relative to "
                                              "(default: the folder of dialogue.json)")
    ap.add_argument("--output", type=Path, default=Path("timeline.json"))
    ap.add_argument("--srt", type=Path, help="also write word-chunk captions (SRT)")
    ap.add_argument("--estimate", action="store_true",
                    help="use words/--wps for lines with no take (planning only)")
    ap.add_argument("--wps", type=float, default=2.3,
                    help="estimate rate in words per second (default 2.3, an observed "
                         "pace for one cast; measure your own voices)")
    ap.add_argument("--lead", type=float, default=0.2,
                    help="seconds before the first line (default 0.2: hook at second 0)")
    ap.add_argument("--max-line-words", type=int, default=14,
                    help="warn above this many words in one line (heuristic, default 14)")
    ap.add_argument("--caption-words", type=int, default=3,
                    help="words per caption chunk (default 3)")
    a = ap.parse_args(argv)
    data = json.loads(a.dialogue.read_text(encoding="utf-8-sig"))
    out = build(data, a.base or a.dialogue.parent, a.estimate, a.wps, a.lead,
                a.max_line_words, a.caption_words)
    a.output.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    if a.srt:
        rows, n = [], 1
        for line in out["lines"]:
            for c in line["captions"]:
                rows.append(f"{n}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n")
                n += 1
        a.srt.write_text("\n".join(rows), encoding="utf-8")
    print(f"{a.output}: {len(out['lines'])} lines, speech ends {out['speech_end']}s, "
          f"total {out['total_duration']}s, {out['spoken_words']} words "
          f"({out['words_per_second']} w/s)")
    for w in out["warnings"]:
        print("WARN", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
