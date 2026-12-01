# Render and recovery

## Before launching

Reconcile processes and receipts for the piece. Validate syntax and inputs, the project root's format, the available duration of every media file, the typeface and weight, the disk budget, and the real renderer version and options. Do not duplicate a live batch or modify its sources or root while it reads them.

Use the installed, tested renderer and read its skill and schema locally. When the version changes, revalidate the affected case before repeating historical flags. Do not patch the renderer or swap backend to avoid a permission block.

## Load and cache

- Light roots or segments reduce load when evidence shows too many players or media on one page. Avoid packaging renders, temporaries and caches as assets.
- If you use hard links, a change to the content from staging also changes the source: never edit the linked asset there.
- Put every transitive input, the recipe, the version and the options in the fingerprint. Reuse a cache only with a matching fingerprint, the expected frame count and a valid decode. Same duration does not prove validity. Preserve an uncertain or stale output for reconciliation; never overwrite it with a blind retry.
- With ffmpeg-skill: `python3 vendor/ffmpeg-skill/scripts/render.py project.json --cache DIR` reuses unchanged stages (**Upstream**).

## Localized changes

- Audio apart: replace or mux only the audio if the picture and timing are the same.
- For an effect or shot: render the needed section or GOP and copy the rest when the parameters and keyframes allow. Work from a base without the defect baked in. Rescaling a format or changing a global clock needs a recomposition, not an incompatible patch.
- At every join verify the sums of frames, PTS, duration and audio. A prefix or suffix concat can advance audio even if the total duration looks right. Inspect frames before, during and after the join and compare copied parts by hash or decode as the change requires. Never join incompatible codecs, resolutions or frame rates by stream copy.

Example join check:

```sh
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,duration -of csv=p=0 joined.mp4
python3 tools/edit-review/edit_review.py strip joined.mp4 --cuts 12.000 --before 5 --after 5
```

## Progress and retries

- Watch recent frames and the log, not just a PID. Limit workers, CPU and extraction processes by local measurement; measuring while another heavy job changes performance does not allow a stable ETA. If a persistent authorized process is needed, launch it detached and record the ID, log and ownership; do not create a recurring schedule for it.
- On an error, identify extraction, load, capture, encoding, mix or permissions before changing parameters. After an uncertain timeout, reconcile the same job. Avoid successive rounds of flags without new evidence.
- Check disk, CPU and GPU before a heavy job and limit concurrency on the same machine by evidence.
- Check your own scripts for syntax before a long operation (`python3 -m py_compile` for Python; the shell's own syntax check for shell scripts; in PowerShell use `${variable}:` when a colon follows a variable). A syntax fix does not require another render of the video.

Documented cases are in [incidents](incidents.md); they are not universal presets.
