#!/usr/bin/env python3
"""Draft the structure of a short epic vertical essay from word timestamps alone.

Input: a JSON file with word timings, either a list or {"words": [...]} of
  {"text": "But", "start": 9.84, "end": 10.1}   (seconds; e.g. from any ASR with word timestamps)

Output (JSON on stdout or --out): the sections of the "epic" structure
  opening images (colour)  ->  turn on black (text only)  ->  return images (black and white)  ->  one final word
plus candidate cut times (word starts every 0.45-1.0 s), the big word of each image cut, and the audio
moments to design around (silence before the turn, hit on the turn, hit AFTER the last word).

Rules taken from the piece that shipped:
 - the turn is the first adversative word (but, yet, however, still, though...) between 30 % and 75 % of the
   speech; if there is none, the longest pause around the middle.
 - the black section lasts until the first pause >= 0.22 s after about 2.5 s of speech.
 - the last word stands alone on black; the video can loop (fade the last frame into the first).
 - cuts of 0.4-1.0 s; cutting every 4 frames reads as "dizzy".

It is a draft, not a final cut: look at the picture choices and fix them by hand.
Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

ADVERSATIVE = ["however", "nevertheless", "even so", "on the other hand", "but", "yet", "still", "though", "although", "except", "instead"]
STOP = set("a an the of to in on at by for from and or is are was were be been it its this that these those with as not no do does did i you he she we they my your his her our their there here so if then than".split())


def load_words(path: str):
    data = json.load(open(path, encoding="utf-8"))
    words = data["words"] if isinstance(data, dict) else data
    out = []
    for w in words:
        t = re.sub(r"[^\w']", "", w["text"])
        if t:
            out.append({"t": t, "n": t.lower(), "s": float(w["start"]), "e": float(w["end"])})
    if not out:
        sys.exit("no words found")
    return out


def find_turn(ws, forced: str | None):
    T = ws[-1]["e"]
    for i, w in enumerate(ws):
        if not 0.3 * T <= w["s"] <= 0.75 * T:
            continue
        two = " ".join(x["n"] for x in ws[i: i + 2])
        if forced:
            if w["n"] == forced.lower():
                return i
            continue
        if any(two.startswith(a) for a in ADVERSATIVE if " " in a) or w["n"] in ADVERSATIVE:
            return i
    gaps = [(ws[i + 1]["s"] - ws[i]["e"], i + 1) for i in range(len(ws) - 1) if 0.35 * T <= ws[i + 1]["s"] <= 0.7 * T]
    return max(gaps)[1] if gaps else None


def cut_times(ws, a, b, lo=0.45, hi=1.0):
    """Cut on word starts, 0.45-1.0 s apart."""
    cuts, last = [a], a
    for w in ws:
        if w["s"] <= last + lo or w["s"] >= b:
            continue
        nxt = next((x["s"] for x in ws if x["s"] > w["s"]), b)
        if w["s"] - last >= hi or nxt - last > hi:
            cuts.append(round(w["s"], 2))
            last = w["s"]
    return cuts


def big_words(ws, a, b):
    """The longest content word between consecutive cuts (the word shown huge on that cut)."""
    cuts = cut_times(ws, a, b) + [b]
    picks = []
    for s, e in zip(cuts[:-1], cuts[1:]):
        chunk = [w for w in ws if s - 0.05 <= w["s"] < e and w["n"] not in STOP]
        if chunk:
            w = max(chunk, key=lambda x: len(x["n"]))
            picks.append({"cut": s, "word": w["t"].upper(), "at": round(max(0, w["s"] - 1 / 30), 3)})  # on screen one frame early
    return picks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", help="word-timestamp JSON")
    ap.add_argument("--turn", help="force the turn word (e.g. but)")
    ap.add_argument("--no-black", action="store_true", help="no turn: one image section + final word")
    ap.add_argument("--tail", type=float, default=0.5, help="seconds after the last word before the end")
    ap.add_argument("--out")
    a = ap.parse_args()
    ws = load_words(a.words)
    gi = None if a.no_black else find_turn(ws, a.turn)
    fi = len(ws) - 1
    secs = []
    if gi is None:
        secs.append({"id": "images", "kind": "images", "grade": "colour", "start": 0, "end": round(ws[fi]["s"] - 0.1, 2)})
    else:
        t0 = round(ws[gi]["s"] - 0.16, 2)
        ne = None
        for j in range(gi + 1, fi):
            if ws[j]["s"] - ws[gi]["s"] >= 2.5 and ws[j + 1]["s"] - ws[j]["e"] >= 0.22:
                ne = j
                break
        ne = ne if ne is not None else min(fi - 2, gi + 8)
        r0 = round(ws[ne + 1]["s"] - 0.06, 2)
        secs.append({"id": "opening", "kind": "images", "grade": "colour", "start": 0, "end": t0})
        secs.append({"id": "turn", "kind": "black-text", "start": t0, "end": r0,
                     "words": [w["t"] for w in ws[gi: ne + 1]], "red_word_rule": "last content word of each phrase"})
        if ws[fi]["s"] - 0.1 - r0 > 1.2:
            secs.append({"id": "return", "kind": "images", "grade": "black-and-white", "start": r0, "end": round(ws[fi]["s"] - 0.1, 2)})
    end_images = secs[-1]["end"]
    total = round(ws[fi]["e"] + a.tail, 2)
    secs.append({"id": "final", "kind": "final-word", "start": end_images, "end": total, "word": ws[fi]["t"].upper(), "loop": True})
    for s in secs:
        if s["kind"] == "images":
            s["cuts"] = cut_times(ws, s["start"], s["end"])
            s["big_words"] = big_words(ws, s["start"], s["end"])
    audio = {"silence_before_turn": None, "hit_on_turn": None, "final_hit_after_last_word": round(ws[fi]["e"] + 0.15, 2)}
    if gi is not None:
        audio["silence_before_turn"] = [round(ws[gi]["s"] - 0.4, 2), round(ws[gi]["s"] - 0.02, 2)]
        audio["hit_on_turn"] = round(ws[gi]["s"] - 0.02, 2)
    res = {"duration": total, "turn_word": ws[gi]["t"] if gi is not None else None, "sections": secs, "audio": audio}
    text = json.dumps(res, indent=1)
    (open(a.out, "w", encoding="utf-8").write(text) if a.out else print(text))


if __name__ == "__main__":
    main()
