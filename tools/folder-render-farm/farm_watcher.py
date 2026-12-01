#!/usr/bin/env python3
"""Watch a folder for render jobs and run them one at a time on this machine.

The "farm" is just a shared or synced folder:

    <farm>/jobs/<id>.json            pending job (written last, atomically)
    <farm>/jobs/<id>.running.json    claimed by the watcher
    <farm>/jobs/<id>.done.json       finished (result summary is added)
    <farm>/jobs/<id>.failed.json     failed (reason is added)
    <farm>/jobs/<id>.log.txt         one line per frame, written by blender_job.py
    <farm>/jobs/<id>.stdout.txt      raw output of the render process
    <farm>/farm_status.json          heartbeat, rewritten every few seconds
    <farm>/STOP_FARM                 create this empty file to stop the watcher

Only files with exactly one dot (`name.json`) are treated as jobs, so reports and
sidecar files must use another name (for example `jobs/<id>/report.json`).
Jobs run in alphabetical order, so a prefix such as `a_` (checks), `b_` (urgent),
`w_` (filler) is a cheap priority system.

Job kinds
---------
blender   Runs `blender -b <blend> -P blender_job.py -- <running job json>`.
command   Runs any command list, for example a ffmpeg encode or a hash script.

See README.md for the full job specification.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json_atomic(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def find_blender(explicit: str | None) -> str | None:
    """Explicit path, then $BLENDER, then PATH, then common install folders."""
    candidates = [explicit, os.environ.get("BLENDER"), shutil.which("blender")]
    candidates += [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        "C:/Program Files/Blender Foundation/Blender 4.2/blender.exe",
        "C:/Program Files/Blender Foundation/Blender 5.0/blender.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


class Farm:
    def __init__(self, root: Path, blender: str | None, heartbeat: float, verbose: bool):
        self.root = root
        self.jobs = root / "jobs"
        self.jobs.mkdir(parents=True, exist_ok=True)
        self.status_path = root / "farm_status.json"
        self.stop_path = root / "STOP_FARM"
        self.blender = blender
        self.heartbeat = heartbeat
        self.verbose = verbose

    def log(self, message: str) -> None:
        line = f"{now()} {message}"
        with (self.root / "farm_log.txt").open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
        if self.verbose:
            print(line, flush=True)

    def status(self, **fields) -> None:
        fields.update(alive=now(), alive_epoch=time.time(), pid=os.getpid())
        write_json_atomic(self.status_path, fields)

    def pending(self) -> list[Path]:
        # exactly one dot: "a_job.json" yes, "a_job.running.json" no, "report.v2.json" no
        found = [Path(p) for p in glob.glob(str(self.jobs / "*.json"))]
        return sorted(p for p in found if p.name.count(".") == 1)

    # -- running one job ---------------------------------------------------
    def build_command(self, job: dict, running: Path) -> list[str]:
        kind = job.get("kind", "blender")
        if kind == "command":
            return [str(part).replace("{job}", str(running)).replace("{farm}", str(self.root))
                    for part in job["command"]]
        if kind != "blender":
            raise ValueError(f"unknown job kind: {kind}")
        if not self.blender:
            raise RuntimeError("Blender not found. Pass --blender or set $BLENDER.")
        blend = self.root / job["blend"]
        if not blend.exists():
            raise FileNotFoundError(f"blend not found: {blend}")
        expected = job.get("sha256")
        if expected and sha256(blend) != expected:
            raise RuntimeError(f"sha256 mismatch for {blend}: the file on this machine is not the one that was submitted")
        for name, digest in (job.get("files_sha256") or {}).items():
            side_file = blend.parent / name
            if not side_file.exists() or sha256(side_file) != digest:
                raise RuntimeError(f"sha256 mismatch or missing sidecar file: {side_file}")
        return [self.blender, "-b", str(blend), "-P", str(HERE / "blender_job.py"), "--", str(running)]

    def count_outputs(self, job: dict) -> int:
        out = job.get("out")
        if not out:
            return 0
        folder = self.root / out
        return len([p for p in folder.glob("*") if p.is_file()]) if folder.is_dir() else 0

    def run_job(self, pending: Path) -> None:
        job_id = pending.name[: -len(".json")]
        running = self.jobs / f"{job_id}.running.json"
        os.replace(pending, running)  # claiming it is atomic: two watchers cannot both win
        self.log(f"JOB {job_id} start")
        self.status(state="rendering", job=job_id)
        started = time.time()
        try:
            job = json.loads(running.read_text(encoding="utf-8"))
            command = self.build_command(job, running)
            stdout = (self.jobs / f"{job_id}.stdout.txt").open("w", encoding="utf-8")
            process = subprocess.Popen(command, cwd=self.root, stdout=stdout, stderr=subprocess.STDOUT)
            while process.poll() is None:
                self.status(state="rendering", job=job_id, outputs_done=self.count_outputs(job),
                            seconds=round(time.time() - started))
                if self.stop_path.exists():
                    process.terminate()
                    break
                time.sleep(self.heartbeat)
            stdout.close()
            ok = process.returncode == 0
            result = {"returncode": process.returncode, "seconds": round(time.time() - started),
                      "outputs": self.count_outputs(job), "finished": now()}
            if ok and job.get("expect_outputs") and result["outputs"] < int(job["expect_outputs"]):
                ok = False
                result["reason"] = f"expected {job['expect_outputs']} outputs, found {result['outputs']}"
        except Exception:  # keep the farm alive no matter what one job does
            ok = False
            result = {"reason": traceback.format_exc(), "finished": now()}
        record = json.loads(running.read_text(encoding="utf-8")) if running.exists() else {}
        record["result"] = result
        final = self.jobs / f"{job_id}.{'done' if ok else 'failed'}.json"
        write_json_atomic(final, record)
        running.unlink(missing_ok=True)
        self.log(f"JOB {job_id} {'done' if ok else 'FAILED'} {result.get('reason', '')[:200]}")

    def loop(self, once: bool, poll: float, idle_exit: float | None) -> None:
        self.log("FARM started")
        self.stop_path.unlink(missing_ok=True)
        idle_since = time.time()
        while not self.stop_path.exists():
            queue = self.pending()
            if not queue:
                self.status(state="idle")
                if once or (idle_exit is not None and time.time() - idle_since > idle_exit):
                    break
                time.sleep(poll)
                continue
            idle_since = time.time()
            self.run_job(queue[0])
        self.status(state="stopped")
        self.log("FARM stopped")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("farm", type=Path, help="farm folder (contains or will contain jobs/)")
    parser.add_argument("--blender", help="path to the Blender executable (default: $BLENDER, PATH, common folders)")
    parser.add_argument("--poll", type=float, default=5.0, help="seconds between queue checks when idle (default 5)")
    parser.add_argument("--heartbeat", type=float, default=5.0, help="seconds between status updates while rendering (default 5)")
    parser.add_argument("--once", action="store_true", help="exit when the queue is empty (useful for tests and cron)")
    parser.add_argument("--idle-exit", type=float, metavar="SECONDS", help="exit after this many idle seconds")
    parser.add_argument("--quiet", action="store_true", help="do not echo the log to the terminal")
    args = parser.parse_args()
    farm = Farm(args.farm.resolve(), find_blender(args.blender), args.heartbeat, not args.quiet)
    farm.loop(args.once, args.poll, args.idle_exit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
