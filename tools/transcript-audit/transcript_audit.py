#!/usr/bin/env python3
"""Audit trail helpers for local transcription. Stdlib only, Python 3.10+. Offline, read-only on media.

Subcommands
  record  MEDIA   hash + duration + settings of one transcription run (writes a small JSON record)
  chunks          plan overlapping chunks for a long recording (offsets you must add back)
  audit           compare a reference text (script, or a reviewed transcript) with recognizer output

The audit is lexical only. It reports encoding damage and word differences and always ends in
status NEEDS_LISTENING: a matching transcript does not prove that the words were spoken cleanly,
and a recognizer that agrees with the script may simply have auto-corrected a slip. A person has
to listen to every flagged spot.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ENCODING_PATTERNS = [
    ("replacement_character", r"�"),
    ("soft_hyphen", r"­"),
    ("mojibake", r"Ã[\u0080-¿]|Â[\u0080-¿]|â€|ï¿½"),
    ("control_character", r"[\x00-\x08\x0b\x0c\x0e-\x1f]"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def encoding_issues(text: str) -> list[dict]:
    found = []
    for name, pattern in ENCODING_PATTERNS:
        for m in re.finditer(pattern, text):
            found.append({"kind": name, "offset": m.start(), "snippet": text[max(0, m.start() - 15): m.end() + 20]})
    return found


def normalize(word: str, strip_accents: bool) -> str:
    s = unicodedata.normalize("NFC", word).casefold()
    if strip_accents:
        s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return "".join(c for c in s if c.isalnum())


def recognizer_text(value) -> str:
    """Accept plain text, {text}, {segments:[{text}]}, {words:[{text|word}]} or a list of those."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(recognizer_text(v) for v in value)
    if "segments" in value:
        return " ".join(s.get("text", "") for s in value["segments"])
    if "words" in value:
        return " ".join(w.get("text", w.get("word", "")) for w in value["words"])
    return value.get("text", "")


def load_text(path: str) -> str:
    raw = Path(path).read_text(encoding="utf-8-sig")
    if path.lower().endswith(".json"):
        return recognizer_text(json.loads(raw))
    return raw


def audit(reference: str, recognized: str, strip_accents: bool = True) -> dict:
    report = {
        "status": "NEEDS_LISTENING",
        "listening_done": False,
        "encoding": {"reference": encoding_issues(reference), "recognized": encoding_issues(recognized)},
        "differences": [],
        "accent_or_case_only": [],
    }
    if any(report["encoding"].values()):
        report["status"] = "BLOCKED_ENCODING"
    ref_words, asr_words = reference.split(), recognized.split()
    ref_n = [normalize(w, strip_accents) for w in ref_words]
    asr_n = [normalize(w, strip_accents) for w in asr_words]
    matcher = difflib.SequenceMatcher(None, ref_n, asr_n, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag != "equal":
            report["differences"].append({
                "kind": tag,
                "reference": " ".join(ref_words[i1:i2]),
                "recognized": " ".join(asr_words[j1:j2]),
                "reference_word_range": [i1, i2],
                "recognized_word_range": [j1, j2],
                "resolution": "unreviewed: may be a speech error or a recognizer error",
            })
        else:
            for r, a in zip(ref_words[i1:i2], asr_words[j1:j2]):
                if normalize(r, False) != normalize(a, False):
                    report["accent_or_case_only"].append({"reference": r, "recognized": a})
    report["token_similarity"] = round(matcher.ratio(), 4)
    if report["differences"] and report["status"] == "NEEDS_LISTENING":
        report["status"] = "REVIEW_DIFFERENCES"
    return report


# --------------------------------------------------------------------------- commands
def cmd_record(args) -> int:
    media = Path(args.media)
    if not media.is_file():
        raise SystemExit(f"Not a file: {media}")
    record = {
        "recorded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_file": media.name,
        "source_sha256": sha256(media),
        "source_bytes": media.stat().st_size,
        "engine": args.engine,
        "model": args.model,
        "language_setting": args.language,
        "chunk_seconds": args.chunk,
        "overlap_seconds": args.overlap,
        "outputs": [],
        "reviewer": args.reviewer,
        "notes": args.note or [],
    }
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(media)],
                             capture_output=True, text=True)
        try:
            record["duration_s"] = round(float(out.stdout.strip()), 3)
        except ValueError:
            record["duration_s"] = None
    for extra in args.output or []:
        p = Path(extra)
        record["outputs"].append({"file": p.name, "sha256": sha256(p) if p.is_file() else None})
    text = json.dumps(record, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


def cmd_chunks(args) -> int:
    if args.overlap >= args.chunk:
        raise SystemExit("--overlap must be smaller than --chunk")
    step = args.chunk - args.overlap
    plan, start, index = [], 0.0, 0
    while start < args.duration:
        end = min(start + args.chunk, args.duration)
        plan.append({"index": index, "start_s": round(start, 3), "end_s": round(end, 3)})
        if end >= args.duration:
            break
        start += step
        index += 1
    for item in plan:
        item["ffmpeg"] = (f"ffmpeg -ss {item['start_s']} -t {round(item['end_s'] - item['start_s'], 3)} "
                          f"-i INPUT -vn -ac 1 -ar 16000 chunk_{item['index']:03d}.wav")
    print(json.dumps({"chunk_s": args.chunk, "overlap_s": args.overlap,
                      "reminder": "Add start_s to every timestamp from chunk N. In each overlap keep ONE side's words and compare the other; check each join for duplicated or missing words.",
                      "chunks": plan}, indent=2))
    return 0


def cmd_audit(args) -> int:
    report = audit(load_text(args.reference), load_text(args.asr), strip_accents=not args.keep_accents)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 2 if report["status"].startswith("BLOCKED") else 0


def self_test() -> None:
    assert audit("hello world", "hello world")["differences"] == []
    assert audit("the quick fox", "the quick brown fox")["differences"][0]["kind"] == "insert"
    assert audit("cafe", "café")["differences"] == [] and audit("cafe", "café")["accent_or_case_only"]
    assert audit("ok", "ok")["status"] == "NEEDS_LISTENING"
    assert audit("ok", "o�k")["status"] == "BLOCKED_ENCODING"
    assert audit("a b c", "a c")["status"] == "REVIEW_DIFFERENCES"
    assert recognizer_text({"segments": [{"text": "a"}, {"text": "b"}]}) == "a b"
    print("transcript_audit self-test: 6 checks passed")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--self-test", action="store_true", help="run the built-in checks and exit")
    sub = p.add_subparsers(dest="command")

    r = sub.add_parser("record", help="write the audit record of one transcription run")
    r.add_argument("media")
    r.add_argument("--engine", required=True, help="recognizer name and version, e.g. whisper.cpp 1.7")
    r.add_argument("--model", required=True, help="model file or name actually used")
    r.add_argument("--language", default="auto", help="language setting passed to the recognizer")
    r.add_argument("--chunk", type=float, help="chunk length used, seconds")
    r.add_argument("--overlap", type=float, help="overlap used, seconds")
    r.add_argument("--output", action="append", help="transcript file to hash (repeatable)")
    r.add_argument("--reviewer", help="person who checked the flagged passages, if any")
    r.add_argument("--note", action="append")
    r.add_argument("-o", "--out")
    r.set_defaults(func=cmd_record)

    c = sub.add_parser("chunks", help="plan overlapping chunks")
    c.add_argument("--duration", type=float, required=True, help="total seconds")
    c.add_argument("--chunk", type=float, default=600.0)
    c.add_argument("--overlap", type=float, default=5.0)
    c.set_defaults(func=cmd_chunks)

    a = sub.add_parser("audit", help="diff a reference text against recognizer output")
    a.add_argument("--reference", required=True, help="script or reviewed transcript (.txt) or a recognizer .json")
    a.add_argument("--asr", required=True, help="fresh recognizer output (.txt or .json)")
    a.add_argument("--keep-accents", action="store_true", help="treat accent differences as word differences")
    a.add_argument("-o", "--out")
    a.set_defaults(func=cmd_audit)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if not args.command:
        parser.error("choose a subcommand or --self-test")
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
