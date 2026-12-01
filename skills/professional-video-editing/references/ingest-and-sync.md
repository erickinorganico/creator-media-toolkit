# Ingest, proxies and sync

Tools below are in `../../../vendor/ffmpeg-skill/scripts/`. Run them as `python3 vendor/ffmpeg-skill/scripts/<name>.py` from the repository root; every one takes `--help`, `--dry-run` and `--json`. Everything here is tagged **Upstream** unless noted: it comes from the pinned tool's own documentation and real-device test corpus, not from a project run.

## 1. Probe before you plan

```sh
python3 vendor/ffmpeg-skill/scripts/probe.py clip.mov --json
python3 vendor/ffmpeg-skill/scripts/probe.py clip.mov --analyze     # adds looks_like_log
```

Or plain ffprobe: `ffprobe -v error -show_streams -show_format -of json clip.mov`.

Write these into the decision log or a `source-manifest.csv` for every file: name, SHA-256, duration, size, codec, frame rate (average and nominal), color transfer and primaries, pixel format, rotation, audio channels and sample rate, camera or device, timecode if present.

Flags that change the plan:

| You see | It means | Do |
| --- | --- | --- |
| Average and nominal frame rate differ (for example 29.8 vs 30) | Variable frame rate, typical for phones and screen recorders | Conform once (`fit.py clip.mp4 --fps 30`) and edit the conformed file; plan accurate cuts, not stream-copy cuts |
| HDR transfer (PQ or HLG), Dolby Vision | Real HDR | Decide: keep HDR for HDR destinations, or `color.py --to-sdr` before SDR delivery |
| 10-bit but SDR (typical action cameras) | 10-bit is a container fact, HDR is a color fact | Do not tone-map; trust the transfer tag |
| Flat grey picture tagged SDR | Log footage | Apply the manufacturer LUT first (see [color](color.md)) |
| Rotation -90 or 90 | Portrait phone clip | Check the displayed orientation in your NLE; keep native vertical composition for vertical deliveries |
| Mono audio | Common on phones | Make it stereo before music or ducking if the deliverable expects stereo (`audio.py --stereo`) |
| Several audio tracks (OBS, iPhone timecode tracks) | Most tools use only the first | Map the track you want explicitly, or remux first |
| No audio (drone) | Sync, silence, loudness steps do not apply | Add narration or music |

Device notes from the same corpus: Zoom and Teams recordings are low bitrate, long and often variable frame rate; phone HEVC cuts fall back to accurate (re-encoded) cuts when frame timing is irregular; 4K 10-bit re-encodes cost about 20 to 25 s per 6 s of footage on a laptop-class CPU, so cut first, then process, and use `--fast` while iterating; never run whole-file tone mapping or interpolation on files over 10 minutes, work on the cut.

## 2. Originals and bins

- `source/` is read-only. Hash on ingest (`sha256sum`) and keep the hashes in the manifest; recompute before conform if anything could have touched the files.
- Keep camera, audio, graphics, music, selects and exports in separate bins or folders. Keep original file names; add your own ID column instead of renaming.
- Download or copy full files before cutting. Seeking over a network for a short clip was reported to take 10+ minutes.
- Name versions `edit-v01`, `edit-v02`; never overwrite a reviewed version.

## 3. Proxies

Make proxies only when playback is slow.

- For editing in an NLE use the NLE's own proxy generator and keep the proxy frame rate identical to the source; stable source IDs in names make relinking exact.
- For machine review (a vision model, a quick look) use `proxy.py`: `python3 vendor/ffmpeg-skill/scripts/proxy.py clip.mov --width 640` (CRF 30, fastest preset, never upscaled, keeps the source dynamic range). `--scale 0.25 --fps 10` is enough for a model that only needs to see the action; `--no-audio` for picture-only review.
- A proxy is never a delivery file. At conform, check there is no offline media and no proxy left in the final export (see [conform and export](conform-and-export.md)).

## 4. Frame rate and timeline

Set the timeline from the delivery brief, not from the first clip: social vertical is commonly 30 fps (some pipelines use 25 or 24; match the destination and be consistent), YouTube accepts the source rate. Mixed rates: conform to the timeline rate with an explicit method (`fit.py --fps`), never rely on silent frame dropping.

## 5. Sync

Offset convention in `sync.py`: a positive offset means the second input started later than the reference, so its sound is delayed to line up; a negative offset means it started earlier and its first seconds are dropped.

```sh
python3 vendor/ffmpeg-skill/scripts/sync.py camera.mp4 lavmic.wav                      # print the offset only
python3 vendor/ffmpeg-skill/scripts/sync.py camera.mp4 lavmic.wav --replace-audio -o synced.mp4
python3 vendor/ffmpeg-skill/scripts/sync.py camA.mp4 camB.mp4 --trim-second -o camB_synced.mp4
python3 vendor/ffmpeg-skill/scripts/sync.py cam.mp4 recorder.wav --fix-drift --replace-audio   # long takes
```

Rules:

1. Prefer a slate or hand clap at the start and end of each take; waveform cross-correlation works on any shared sound, a clap makes it unambiguous.
2. `confidence` under 0.3, or an offset larger than about 60% of the analysis window, is probably wrong. Enlarge `--analyze-seconds` or sync on a clap.
3. Takes longer than about 10 minutes from separate devices: always `--fix-drift`.
4. Verify: run `sync.py` again on the synced output. Offset should be about 0 (and drift about 0 ppm with `--fix-drift`).
5. These tools align audio to audio. They do not check lip sync. Watch the head, middle and last minute at 1x; a device with its own internal audio-video offset can still be out.
6. Multicam: `multicam.py camA.mp4 camB.mp4 --offsets-only` first, check every camera's `confidence`, then `--switch "0-12:0,12-30:1,30-45:0"` (times on the reference timeline; gaps fall back to camera 0). `--switch energy` picks the loudest camera, which is not the same as the person speaking: it works only when each speaker has their own mic.
7. Do not mix different frame rates or sample rates in one stream-copy join. Re-encode (`cut.py --accurate`) or conform first.

## 6. Timecode and relinking

If cameras carry timecode and were jam-synced, use it for coarse alignment and the waveform for the final frame-accurate nudge. Record the offset you applied per source in the manifest so any rebuild is reproducible.

## 7. What "ingest done" means

- Manifest complete with hashes; variable-frame-rate and HDR/Log decisions written down.
- Timeline spec written (resolution, fps, color space, audio layout).
- Sync verified on head, middle and tail of the longest take.
- Proxies (if any) named with stable IDs; originals untouched.
