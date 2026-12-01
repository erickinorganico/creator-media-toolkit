---
name: lego-renderfarm-production
description: "Produce long brick-animation videos with a render farm that is only a folder: look-dev before queueing, hash-verified batches, rendering only the frames the edit uses (odd frames for twos), priority by file name, resumable jobs, building clips piece by piece with click sounds, and the QA that must pass before delivery. Includes a portable folder-farm tool (watcher, submitter, Blender job). Use for any multi-shot or re-render run."
---

# Render-farm production for brick animation

A long brickfilm is hundreds of frames per shot at 10-16 s each on a good GPU. The work is not rendering; it is never rendering the wrong thing. This skill is the discipline around the queue.

## When to use / when not

- Use for any run of more than a few minutes of render: a multi-shot video, a re-render after a fix, masks for the finishing layer, library batches.
- Not for look decisions ([lego-cinematic-look](../lego-cinematic-look/SKILL.md)), cameras ([lego-cinematic-camera](../lego-cinematic-camera/SKILL.md)) or the cut ([lego-dynamic-edit](../lego-dynamic-edit/SKILL.md), [lego-cinematic-finishing](../lego-cinematic-finishing/SKILL.md)).
- One frame or one short clip on your own machine does not need a farm: run Blender directly.

## Inputs and tools

- A scene script or `.blend`, the list of frames the edit needs, a machine with Blender and a GPU.
- [folder-render-farm](../../tools/folder-render-farm/README.md): `farm_watcher.py` on the render machine, `submit_job.py` anywhere that sees the folder, `blender_job.py` inside Blender (resumable, hash-checked, writes `.part` then renames).
- [check_frames.py](../../tools/brickfilm-kit/check_frames.py) and [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py) for the QA, [fstop_calc.py](../../tools/brickfilm-kit/fstop_calc.py) for cheap focus decisions, [post_twos.py](../../tools/brickfilm-kit/post_twos.py) to encode.

## Reference numbers

| Use | Resolution | Samples | Frames | Time (RTX-class GPU) |
|---|---|---|---|---|
| Look-dev | 50 % of final (960x402) or 480x270 | 8-48 | 1-12 key frames | 1-5 s/frame |
| Final | 1920x804 | 40-100 | odd frames only (`--step 2`) | 9-16 s/frame |
| Cloud CPU test with the bpy module | 12-25 % | 8-16 | key frames or all | 2-18 s/frame |
| Example scene on 2 CPU cores | 640x268 | 8 | one frame | about 3.3 s/frame |

A full composition of 231 s took about 70 minutes on the GPU. Rendering only the frames the edit uses saved about 40 %.

## Procedure

1. **Build in the cloud or on a laptop, render on the GPU.** Run at most two Blender processes at once on an 8 GB machine; a third dies of memory.
2. **Look-dev every NEW scene before it enters the queue.** One or two frames at low resolution and 8 samples. It catches doors lying down (an object whose `rotation_mode` is quaternion ignores `rotation_euler`; switch to XYZ first), walls that are too short and show the sky, and cameras glued to a nape (everything out of focus). Use the example's `--frames ... --no-render` and `--quality draft` switches for this.
3. **Corrected scene = new file name** (`_v7b`, `_v7c`). Never overwrite a `.blend` that a job may have taken.
4. **Verified batches.** Submit with `submit_job.py` (copy, read back, hash, write the JSON last). The watcher refuses a file whose hash does not match. If you use a bridge that can leave OLD content for a file of the same size when you reuse the same staged path, upload from a new folder each time and read the file back to compare hashes. Do not release the renders in the same batch as the verification: release them after the receipt says everything is OK (otherwise the render can run first and fail).
5. **Render only the used frames.** From the EDL or the timeline compute, for each shot and camera, the frames used plus two of handle, odd numbers only. The rest falls back to the previous render (keep a `fallback` per source). Check with `check_frames.py --first N --last M --step 2`.
6. **Priority by name** (the watcher takes alphabetical order): `a_` verifications and look-dev, `m` masks, `q` shots with faces, `r` new scenes, `s` optional close-ups, `t` corrections, `z` compositing and encodes. Put a job between others with an intermediate name (`q06b`).
7. **Auxiliary passes** (masks, mattes): the same `.blend` with everything else hidden for render (`hide_render`), not a holdout of the whole scene (memory). About 0.4 s/frame.
8. **Partial re-render after a fix.** Rebuild deterministically (same seeds), work out which frames change (for a face decal: frames where it enters the framing, using `world_to_camera_view` over its vertices), render those first, close-ups first, merge with old frames, and image-diff to prove that only the expected area changed.
9. **Resume, do not restart.** Submitting the same job again skips frames that exist. Keep a separate preview folder so partial files cannot enter the master.
10. **Cancel** a job that has not started by overwriting it with a harmless command job. Never edit `.running` or `.done` files.
11. **Encode** with `post_twos.py` (frames at 12 fps, concat by duration, `fps=24`), build the sound from animation cues, and run the QA.

## Minimum level before delivering

- **Assembly sound:** every piece that snaps in has a click (random among 2-3 samples, +-4 % pitch, +-2 dB). Add room tone, impacts for doors and boxes, a whoosh on cuts. Master -14 LUFS, -1.5 to -2 dBTP, ducking -6 dB under the voice. Never deliver with the voice alone.
- **Build animation:** stacks, piles and sets are ASSEMBLED piece by piece (each piece falls 9 mm, snaps and rebounds 0.5 mm on twos), not shown already built.
- **A different camera per shot:** dolly along a pavement, high crane coming down, over the shoulder, eye-level close-up, slow push-ins. The same frontal camera for a whole video is rejected.
- **A living world:** sky with clouds and a sun visible only to camera rays, trees in pots, bushes and flowers.
- **Heads** nod at most +-2 degrees; a brick head only turns about the vertical axis.
- No loose arms when a shoulder shows: full figure and a reach function.

## Sound from animation

Read the frames where pieces snap, doors close and plates slide from the scene's animation curves (or have the scene script export `cues.json`, as the example does), convert to seconds with `frames_to_cues.py` (frame f is at (f-1)/24 s; divide by the speed factor if the cut is sped up) and mix with `mix_cues.py`. Do not touch the voice, only the master gain. Details: [references/farm-checklists.md](references/farm-checklists.md).

## Review criteria

- Contact sheet at the middle of every shot (finds flat shots and 3D shots that are really paper); lips in close-ups (open on A, closed on C); `ffprobe` frame count equals duration x 24 with less than a frame of padding; full decode; loudnorm measurement.
- First, last and one interior frame of each shot opened by eye. Missing or near-black frames reported by `check_frames.py`.
- If a master is wrong: write `DO-NOT-USE-<version>.txt` in its folder and rebuild in another folder. Each version goes to a new folder.

## Proven vs experimental

- **Proven:** the folder protocol, priority names, hash verification, only-used-frames, resume, look-dev first, the minimum level above. These came from a 231 s production and from smaller runs.
- **Tested here:** the portable tool with a stand-in Blender executable and a dummy bpy job (state machine, hash refusal on a tampered file, resume); the example scene at draft quality on CPU.
- **Not tested here:** a real GPU, a networked drive, more than one agent submitting at once.

## Worked example

```
python tools/folder-render-farm/farm_watcher.py farm/ --blender blender      # on the render machine
python tools/folder-render-farm/submit_job.py farm/ scene.blend --id a_look_walk \
    --frames 1,129,241,313,361,473 --samples 8 --res 640x268                  # look-dev first
python tools/brickfilm-kit/contact_sheet.py farm/jobs/a_look_walk/frames sheet.png --cols 6
python tools/folder-render-farm/submit_job.py farm/ scene.blend --id shot01_v1 \
    --frames 1-480 --step 2 --samples 100 --res 1920x804
python tools/brickfilm-kit/check_frames.py farm/jobs/shot01_v1/frames --first 1 --last 479 --step 2 --size 1920x804
```
The example scene script writes its own `scene.blend` and `cues.json`; hand that `.blend` to the first command. See [references/farm-checklists.md](references/farm-checklists.md) for the bridge limits and the checklist.
