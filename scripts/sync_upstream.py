#!/usr/bin/env python3
"""Install upstream dependencies (git submodules) from manifest/sources.yaml and link their skills.

Usage:
  python scripts/sync_upstream.py                 # core + recommended groups
  python scripts/sync_upstream.py --all           # every group
  python scripts/sync_upstream.py --only hyperframes tesseract
  python scripts/sync_upstream.py --global        # also link into ~/.agents/skills and ~/.claude/skills
  python scripts/sync_upstream.py --no-fetch      # only (re)link from what is already in vendor/
  python scripts/sync_upstream.py --dry-run
  python scripts/sync_upstream.py --update      # bump submodules to the latest upstream commit (then commit)

What it does
  1. Upstream repos are git submodules under vendor/<id>/, pinned to an exact commit by this repo.
     The script runs `git submodule update --init --depth 1` for each selected source
     (`--update` moves them to the latest commit of their `ref` instead; commit the result to re-pin).
     Sources of the `reference` group are not submodules: with --all they are cloned into vendor/_extra/<id>/.
  2. Links (symlink, or a copy on Windows without symlink rights) every listed skill folder into
     .agents/skills/<name> and .claude/skills/<name> in this repo. In-house skills from skills/
     are linked first and always win name clashes; then sources in manifest order.
  3. Writes vendor/LOCK.json with the exact commit of every repo, and prints a report.

Requires: git, Python 3.9+. PyYAML is used if present; otherwise a tiny built-in parser reads the manifest.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest" / "sources.yaml"
VENDOR = ROOT / "vendor"
LINK_DIRS = [ROOT / ".agents" / "skills", ROOT / ".claude" / "skills"]
DEFAULT_GROUPS = {"core", "recommended"}


def load_manifest() -> list[dict]:
    try:
        import yaml  # type: ignore
        return yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))["sources"]
    except ImportError:
        return _mini_yaml_sources(MANIFEST.read_text(encoding="utf-8"))


def _mini_yaml_sources(text: str) -> list[dict]:
    """Minimal reader for the subset of YAML used in sources.yaml (no PyYAML needed)."""
    sources, cur, key = [], None, None
    for raw in text.splitlines():
        line = raw.split(" #")[0].rstrip() if not raw.strip().startswith("#") else ""
        if not line.strip():
            continue
        ind = len(line) - len(line.lstrip())
        s = line.strip()
        if ind == 2 and s.startswith("- id:"):
            cur = {"id": s.split(":", 1)[1].strip()}
            sources.append(cur)
            key = None
        elif cur is not None and ind == 4 and ":" in s and not s.startswith("- "):
            k, v = s.split(":", 1)
            v = v.strip()
            key = k.strip()
            if v.startswith("{") and v.endswith("}"):
                d = {}
                for pair in v[1:-1].split(","):
                    if ":" in pair:
                        a, b = pair.rsplit(":", 1)
                        d[a.strip().strip("\"'")] = b.strip().strip("\"'")
                cur[key] = d
            elif v in ("", ">"):
                cur[key] = [] if key in ("skills", "install") else ({} if key == "link_as" else "")
            elif v == "[]":
                cur[key] = []
            else:
                cur[key] = v.strip("\"'")
        elif cur is not None and ind >= 6 and key:
            if s.startswith("- "):
                if not isinstance(cur.get(key), list):
                    cur[key] = []
                cur[key].append(s[2:].strip().strip("\"'"))
            elif ":" in s and isinstance(cur.get(key), dict):
                a, b = s.split(":", 1)
                cur[key][a.strip().strip("\"'")] = b.strip().strip("\"'")
            elif isinstance(cur.get(key), str):
                cur[key] = (cur[key] + " " + s).strip()
    return sources


def git(*args, cwd=None, check=True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def submodule_paths() -> set[str]:
    r = subprocess.run(["git", "config", "-f", str(ROOT / ".gitmodules"), "--get-regexp", r"^submodule\..*\.path$"],
                       capture_output=True, text=True)
    return {line.split()[1] for line in r.stdout.splitlines() if line.strip()}


SUBMODULES: set[str] = set()


def src_dir(src: dict) -> Path:
    rel = f"vendor/{src['id']}"
    return ROOT / rel if rel in SUBMODULES else VENDOR / "_extra" / src["id"]


def fetch(src: dict, dry: bool, update: bool = False) -> str | None:
    rel = f"vendor/{src['id']}"
    if rel in SUBMODULES:
        if dry:
            print(f"  would init submodule {rel}")
            return None
        args = ["submodule", "update", "--init", "--depth", "1"] + (["--remote"] if update else []) + ["--", rel]
        git(*args, cwd=ROOT)
        return git("rev-parse", "HEAD", cwd=ROOT / rel)
    dest = VENDOR / "_extra" / src["id"]
    url = f"https://github.com/{src['repo']}.git"
    ref = src.get("ref") or "main"
    if dry:
        print(f"  would sync {src['repo']}@{ref} -> vendor/{src['id']}")
        return None
    if not (dest / ".git").exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["git", "clone", "--depth", "1", "--branch", ref, url, str(dest)],
                           capture_output=True, text=True)
        if r.returncode != 0:  # ref may be a commit sha
            git("clone", url, str(dest))
            git("checkout", ref, cwd=dest)
    else:
        git("fetch", "--depth", "1", "origin", ref, cwd=dest)
        git("checkout", "-q", "FETCH_HEAD", cwd=dest)
    return git("rev-parse", "HEAD", cwd=dest)


def link(target: Path, name: str, dry: bool) -> None:
    for d in LINK_DIRS:
        dst = d / name
        if dry:
            continue
        d.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        elif dst.exists():
            shutil.rmtree(dst)
        try:
            os.symlink(os.path.relpath(target, d), dst, target_is_directory=True)
        except (OSError, NotImplementedError):
            shutil.copytree(target, dst)  # Windows without Developer Mode


def link_global(names: dict[str, Path], dry: bool) -> None:
    home = Path.home()
    for d in [home / ".agents" / "skills", home / ".claude" / "skills"]:
        for name, target in names.items():
            dst = d / name
            if dry or dst.exists():
                continue  # never overwrite a user's existing global skill
            d.mkdir(parents=True, exist_ok=True)
            try:
                os.symlink(target, dst, target_is_directory=True)
            except (OSError, NotImplementedError):
                shutil.copytree(target, dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--global", dest="glob", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--update", action="store_true", help="move submodules to the latest commit of their ref")
    a = ap.parse_args()
    SUBMODULES.update(submodule_paths())

    sources = load_manifest()
    if a.only:
        sources = [s for s in sources if s["id"] in a.only]
    elif not a.all:
        sources = [s for s in sources if s.get("group", "core") in DEFAULT_GROUPS]

    linked: dict[str, Path] = {}
    report = {"linked": [], "duplicates": [], "missing": [], "failed": []}

    # In-house skills first: they always win.
    for sk in sorted((ROOT / "skills").glob("*/SKILL.md")):
        linked[sk.parent.name] = sk.parent
        link(sk.parent, sk.parent.name, a.dry_run)
        report["linked"].append(f"{sk.parent.name} (in-house)")

    lock = {}
    lock_path = VENDOR / "_extra" / "LOCK.json"

    for s in sources:
        print(f"[{s.get('group', '?')}] {s['id']}  ({s['repo']})")
        if not a.no_fetch:
            try:
                sha = fetch(s, a.dry_run, a.update)
                if sha:
                    lock[s["id"]] = {"repo": s["repo"], "ref": s.get("ref"), "commit": sha}
            except Exception as e:  # keep going; report at the end
                report["failed"].append(f"{s['id']}: {e}")
                continue
        rename = s.get("link_as") or {}
        for rel in s.get("skills") or []:
            folder = (src_dir(s) / rel).resolve()
            base = Path(rel).name if rel != "." else "."
            name = rename.get(base, base if base != "." else s["id"])
            if not a.dry_run and not (folder / "SKILL.md").exists():
                report["missing"].append(f"{s['id']}:{rel}")
                continue
            if name in linked:
                report["duplicates"].append(f"{name} from {s['id']} (kept {linked[name]})")
                continue
            linked[name] = folder
            link(folder, name, a.dry_run)
            report["linked"].append(f"{name} ({s['id']})")

    if a.glob:
        link_global(linked, a.dry_run)

    if not a.dry_run and lock:
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path.write_text(json.dumps(lock, indent=2))  # resolved commits (submodule pins live in git)

    print(f"\nLinked skills: {len(report['linked'])}")
    for k in ("duplicates", "missing", "failed"):
        if report[k]:
            print(f"{k.capitalize()} ({len(report[k])}):")
            for x in report[k]:
                print("  -", x)
    return 1 if report["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
