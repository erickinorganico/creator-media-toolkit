#!/usr/bin/env python3
"""Which layers of a finished edit must be redone after a change, and which can be reused?

Deterministic, offline, touches no files. It is a dependency table, not an authorization to
regenerate anything and not proof that a reused layer is still valid: keep a fingerprint
(inputs + recipe + tool version) per layer and compare it before reusing.

  python invalidation_plan.py music dialogue_cut
  python invalidation_plan.py --json effect_windows
  python invalidation_plan.py --list
  python invalidation_plan.py --self-test

Changes: script, voice, dialogue_cut, format, music, sfx, effect_windows, shot, source_grade, captions
"""
from __future__ import annotations

import argparse
import json
import sys

# change -> layers that depend on it directly
DEPENDS = {
    "script": ["voice"],
    "voice": ["word_timing", "mix", "segments_with_new_audio"],
    "dialogue_cut": ["word_timing", "mix", "segments_with_new_audio"],  # a re-cut shifts every later time
    "word_timing": ["captions", "anchored_cuts", "anchored_graphics", "silence_windows", "sfx_placement"],
    "format": ["layout", "full_render", "captions_layout"],
    "music": ["mix"],
    "sfx": ["mix"],
    "mix": ["audio_remux"],
    "effect_windows": ["gop_windows_touched"],
    "shot": ["segment_of_that_shot"],
    "source_grade": ["segments_from_that_source"],
    "captions": ["segments_with_changed_cues"],
}

REUSE = {
    "music": ["picture (stream copy)", "visual QA record", "captions", "dialogue"],
    "sfx": ["picture (stream copy)", "visual QA record", "dialogue", "music bed"],
    "effect_windows": ["rest of the picture (copy packets from a keyframe)", "approved audio (copy)"],
    "shot": ["segments with an identical fingerprint", "audio"],
    "source_grade": ["shots from other sources", "audio"],
    "voice": ["footage not anchored to words", "source selection", "approved music"],
    "dialogue_cut": ["source selection", "approved music (re-fit its length)", "shots not anchored to words"],
    "format": ["script", "voice", "approved music", "source selection"],
    "script": ["unaffected source selection", "approved music"],
    "captions": ["audio", "shots without changed cues"],
}

NEVER = {
    "music": ["re-render the picture", "loop a short sample as a long bed", "stack the old bed under the new one"],
    "effect_windows": ["re-export everything", "patch a master that already has the defect baked in"],
    "voice": ["keep two dialogue versions live", "reuse captions timed to the old take"],
    "dialogue_cut": ["keep anchors (captions, graphics, SFX) at their old times"],
    "format": ["cancel or overwrite an earlier export without reconciling its job ID and owner"],
}


def closure(changes: list[str]) -> list[str]:
    redo: list[str] = []
    queue = list(changes)
    while queue:
        item = queue.pop(0)
        for dep in DEPENDS.get(item, []):
            if dep not in redo:
                redo.append(dep)
                queue.append(dep)
    return redo


def plan(changes: list[str]) -> dict:
    for c in changes:
        if c not in DEPENDS:
            raise SystemExit(f"unknown change: {c} (known: {', '.join(sorted(DEPENDS))})")
    redo = closure(changes)
    reuse = sorted({r for c in changes for r in REUSE.get(c, [])})
    never = sorted({n for c in changes for n in NEVER.get(c, [])})
    audio_changes = "mix" in redo or "segments_with_new_audio" in redo
    picture_changes = any(x in redo for x in ("full_render", "gop_windows_touched", "segment_of_that_shot",
                                               "segments_from_that_source", "segments_with_changed_cues",
                                               "segments_with_new_audio", "anchored_graphics"))
    if audio_changes:
        reuse = [r for r in reuse if r not in {"audio", "approved audio (copy)", "music bed", "dialogue"}]
    if picture_changes:
        reuse = [r for r in reuse if not r.startswith("picture (stream copy)") and r != "visual QA record"]
        never = [n for n in never if n != "re-render the picture"]
    reuse = [r for r in reuse if r not in redo and r.split(" (")[0] not in redo]
    if "full_render" in redo:
        reuse = [r for r in reuse if not any(k in r for k in ("stream copy", "rest of the picture", "identical fingerprint", "without changed cues"))]
        never = [n for n in never if n != "re-export everything"]
    return {
        "changes": changes,
        "redo": redo,
        "reuse_if_fingerprint_unchanged": reuse,
        "never": never,
        "qa": "Re-check only what was redone plus its joins (frame counts, timestamps, decode, audio clock, identical suffix). Cite the earlier QA record of untouched layers by file hash.",
    }


def self_test() -> None:
    p = plan(["music"])
    assert p["redo"] == ["mix", "audio_remux"] and "picture (stream copy)" in p["reuse_if_fingerprint_unchanged"]
    p = plan(["voice"])
    assert {"word_timing", "captions", "mix"} <= set(p["redo"]) and "captions" not in p["reuse_if_fingerprint_unchanged"]
    p = plan(["music", "dialogue_cut"])
    assert "picture (stream copy)" not in p["reuse_if_fingerprint_unchanged"]
    assert "captions" not in p["reuse_if_fingerprint_unchanged"]
    p = plan(["format"])
    assert "full_render" in p["redo"] and not any("stream copy" in r for r in p["reuse_if_fingerprint_unchanged"])
    p = plan(["effect_windows"])
    assert p["redo"] == ["gop_windows_touched"] and p["reuse_if_fingerprint_unchanged"]
    print("invalidation_plan self-test: 5 checks passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("changes", nargs="*", help="one or more changes (see --list)")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument("--list", action="store_true", help="list known changes")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.list:
        print("\n".join(sorted(DEPENDS)))
        return 0
    if not args.changes:
        ap.error("give at least one change, or --list")
    result = plan(args.changes)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Changes:", ", ".join(result["changes"]))
        print("Redo:   ", ", ".join(result["redo"]) or "-")
        print("Reuse (only if the fingerprint is unchanged):")
        for r in result["reuse_if_fingerprint_unchanged"]:
            print("  -", r)
        print("Never:")
        for n in result["never"]:
            print("  -", n)
        print("QA:", result["qa"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
