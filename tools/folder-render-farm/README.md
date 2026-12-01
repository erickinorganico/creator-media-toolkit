# folder-render-farm

A render farm that is only a folder. One machine with a GPU runs `farm_watcher.py`; any number of agents or people drop jobs into the same folder (shared drive, synced folder, network share). Python 3.10+, standard library only; Blender is needed on the render machine only.

```
farm/
  jobs/<id>/scene.blend         the scene (copied by submit_job.py)
  jobs/<id>.json                pending job; written LAST and atomically
  jobs/<id>.running.json        claimed by the watcher
  jobs/<id>.done.json           finished, with a result summary
  jobs/<id>.failed.json         failed, with the reason
  jobs/<id>.log.txt             one line per frame
  jobs/<id>/frames/f_0001.png   output (written as .part then renamed)
  farm_status.json              heartbeat, rewritten every few seconds
  STOP_FARM                     create this empty file to stop the watcher
```

## Quick start

```
# render machine
python farm_watcher.py farm/ --blender /path/to/blender

# any machine that sees the folder
python submit_job.py farm/ scene.blend --id a_look_shot01 --frames 1,121,241,361 --samples 48 --percent 50
python submit_job.py farm/ scene.blend --id shot01_v1 --frames 1-480 --step 2 --samples 100 --res 1920x804
python submit_job.py farm/ --id z_encode --command ffmpeg -y -framerate 12 -i jobs/shot01_v1/frames/f_%04d.png out.mp4
```

## Rules the tools enforce

- Submission order is copy, read back, hash, then write the job JSON last. The watcher only sees complete jobs, and refuses to render a `.blend` whose SHA-256 differs from the job (a stale or half-synced copy).
- Only files named `name.json` (one dot) are jobs; reports and sidecar files must use other names.
- Jobs run in alphabetical order. Prefix names for priority: `a_` checks and look-dev, `b_` urgent, `m` masks, `q` shots with faces, `r` new scenes, `t` corrections, `w_` filler, `z` compositing and encodes. To squeeze a job in between, use an intermediate name (`q06b`).
- Frames that already exist are skipped, so submitting the same job again resumes it. Outputs are written as `.part` then renamed: a crash never leaves a half frame that looks complete.
- `expect_outputs` fails a job that finishes with fewer files than promised.
- To cancel a job that has not been taken, overwrite it with a harmless command job. Never touch `.running.json` or `.done.json` by hand.

## Job kinds

`blender` (default): `blender -b <blend> -P blender_job.py -- <running job json>`. Fields: `frames`, `step`, `samples`, `res`, `percent`, `engine`, `format`, `quality`, `out`, `name`, `script`, `log`, `sha256`, `files_sha256`, `expect_outputs`. See the header of `blender_job.py`.

`command`: any command list; `{job}` and `{farm}` are substituted.

## Tested

Run with a stand-in `blender` executable and a dummy bpy job: the state machine (pending, running, done), the SHA-256 refusal on a tampered file, resume after a deleted frame, and the heartbeat. Not tested against a real GPU or a networked drive; check the first frame of every new machine by hand.
