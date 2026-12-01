"""Render one job inside Blender.  Used by farm_watcher.py and runnable by hand:

    blender -b scene.blend -P blender_job.py -- path/to/job.json

Job fields (all optional except what you want to override from the .blend):
    frames     "1-240" or "1,5,9"  (a list keeps its order: put the frames you will review first)
    step       2 renders only odd frames of an animation on twos (used with a range)
    samples    Cycles samples (ignored by EEVEE)
    res        [width, height], with optional "percent" (use 12-25 for cheap tests)
    engine     "CYCLES" (default: whatever the .blend uses) or "BLENDER_EEVEE_NEXT"/"BLENDER_EEVEE"
    format     PNG (default), JPEG or OPEN_EXR; "quality" for JPEG
    out        output folder, relative to the farm folder (the parent of jobs/) or absolute
    name       frame file prefix, default "f_" -> f_0001.png
    script     a .py that runs inside the .blend before rendering (quick fixes, camera swaps)
    log        path of the log file (default jobs/<id>.log.txt)

The job skips frames that already exist, so an interrupted job is resumed by
submitting it again.  Frames are written to "<name>.part" first and renamed, so a
crash cannot leave a half-written frame that looks finished.
"""
import json
import os
import runpy
import sys
import time

if '--help' in sys.argv or '-h' in sys.argv:
    print(__doc__)
    raise SystemExit(0)

import bpy

job_path = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
cfg = json.load(open(job_path, encoding="utf-8"))
farm_root = os.path.dirname(os.path.dirname(job_path))
job_id = os.path.basename(job_path).split(".")[0]


def resolve(path):
    return path if os.path.isabs(path) else os.path.join(farm_root, path)


out_dir = resolve(cfg.get("out", f"jobs/{job_id}/frames"))
os.makedirs(out_dir, exist_ok=True)
log_path = resolve(cfg.get("log", f"jobs/{job_id}.log.txt"))
os.makedirs(os.path.dirname(log_path), exist_ok=True)
log_file = open(log_path, "a", encoding="utf-8")


def log(message):
    log_file.write(time.strftime("%H:%M:%S ") + message + "\n")
    log_file.flush()


scene = bpy.context.scene
if cfg.get("engine"):
    scene.render.engine = cfg["engine"]


def pick_gpu():
    """Use the best GPU back end that has a device; fall back to CPU."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return "CPU"
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devices = [d for d in prefs.devices if d.type == kind]
            if devices:
                for d in prefs.devices:
                    d.use = d.type == kind
                return kind
        except Exception as error:  # a back end that is not installed raises
            log(f"no {kind}: {error}")
    return "CPU"


device = "n/a"
if scene.render.engine == "CYCLES":
    device = pick_gpu()
    scene.cycles.device = "GPU" if device != "CPU" else "CPU"
log(f"DEVICE {device} | Blender {bpy.app.version_string} | engine {scene.render.engine}")

if cfg.get("script"):
    runpy.run_path(resolve(cfg["script"]), run_name="__main__")
if cfg.get("samples") and scene.render.engine == "CYCLES":
    scene.cycles.samples = int(cfg["samples"])
if cfg.get("res"):
    scene.render.resolution_x, scene.render.resolution_y = cfg["res"]
    scene.render.resolution_percentage = int(cfg.get("percent", 100))

fmt = cfg.get("format", "PNG")
scene.render.image_settings.file_format = fmt
if fmt == "JPEG":
    scene.render.image_settings.quality = int(cfg.get("quality", 95))
ext = {"JPEG": "jpg", "PNG": "png", "OPEN_EXR": "exr"}[fmt]
prefix = cfg.get("name", "f_")

spec = str(cfg.get("frames", f"{scene.frame_start}-{scene.frame_end}"))
if "-" in spec:
    first, last = [int(x) for x in spec.split("-")]
    frames = list(range(first, last + 1, int(cfg.get("step", 1))))
else:
    frames = [int(x) for x in spec.split(",")]

started = time.time()
rendered = 0
for frame in frames:
    final = os.path.join(out_dir, f"{prefix}{frame:04d}.{ext}")
    if os.path.exists(final) and os.path.getsize(final) > 0:
        continue
    scene.frame_set(frame)
    partial = final + ".part"
    scene.render.filepath = partial
    tick = time.time()
    bpy.ops.render.render(write_still=True)
    # Blender may append the extension: find what it wrote and rename atomically.
    written = partial if os.path.exists(partial) else partial + "." + ext
    os.replace(written, final)
    rendered += 1
    log(f"FRAME {frame} {time.time() - tick:.1f}s")
log(f"DONE {rendered} new frames of {len(frames)} in {time.time() - started:.0f}s")
