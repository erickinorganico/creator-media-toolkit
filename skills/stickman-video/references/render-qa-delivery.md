# Render, encode, QA, handoff

## Render (resumable)

```text
node render.mjs <episode> --format h --workers 4          # 16:9 -> render/<ep>/h_raw.mp4
node render.mjs <episode> --format v --workers 4          # 9:16 -> v_raw.mp4
node render.mjs <episode> --format v --until 10           # 10 s test
```

- 30 fps. The browser draws and JPEG-encodes frames (quality 93) in batches of 10 per round trip; x264 `veryfast` at crf 17 stores blocks of 150 frames (5 s). Blocks are written to `.tmp.mp4` and renamed when finished: if the run is cut off, run the same command and it skips finished blocks. At the end the blocks are concatenated with no recompression.
- Workers: about one per two cores. A container restart killed long renders before the blockwise write existed.
- Speed on two cores (measured): 1 minute of video takes about 1.4 min in 16:9 and 1.5 min in 9:16; the per-frame screenshot method needed about 3.5 to 4 min.
- Run `probe` in both formats first.
- Never overwrite a raw file while another process reads it.

## Final encode

| Version | Video | Audio | Use |
| --- | --- | --- | --- |
| final | x264 `veryfast` (use `medium` for the best quality per MB), crf 21, maxrate 6 Mb/s, bufsize 12M, yuv420p, `noise=alls=3:allf=t` (fine film grain, part of the look), faststart | AAC 192k at 48 kHz | Upload |
| light | 2-pass, bitrate computed to fit `--mb` (29 by default) | AAC 128k | Chat, review, phones |

For short vertical pieces graded in a different look: `-preset slow -crf 21 -maxrate 4.2M -bufsize 8.4M` (under 30 MB), crf 22 and maxrate 3.2M for 55 to 68 s, and a social version under 9 MB with two passes (about 1.05 Mb/s for 55 s, 0.88 Mb/s for 68 s). Use a copy-audio option when the approved audio lives inside another MP4.

## QA of the raw file

The grain of the final hides freezes: scan the **raw** file. A scan of 96x54 grayscale frames is enough and fast:

| Defect | Rule |
| --- | --- |
| Freeze | Mean frame difference under 0.02 (of 255) for 0.4 s or more; ignore list for intentional holds |
| One-frame flash | Frame differs from both neighbours by more than 6 while the neighbours differ from each other by less than 0.35 times the smaller jump |
| Black | Mean luma under 6 for 0.1 s or more, excluding the first and last 3 frames; under 0.5 s is normally a fade |
| Loudness | `ebur128=peak=true`: -14 plus or minus 0.5 LUFS; peak at or below -1 dBTP |
| Sync | Envelope correlation of the original voice and the video audio, in the first 60 s, search plus or minus 300 ms around `VO`; pass within 40 ms |

Results: write `<video>.qa.json` and a sheet of the suspicious frames. In the reference runs this found 8 flashes (a neon flicker) and 25 still stretches (graphics and inserts without secondary animation) that nobody had noticed; on a clean episode it found 0 flashes, 1 intentional still title, -14.0 LUFS and 0 ms offset. It also detects a 0.8 s freeze and a single flash inserted on purpose in a test. The free `../../../vendor/ffmpeg-skill/scripts/check.py <file> --platform youtube|reels|tiktok|shorts` adds a platform spec check.

## Before delivering

- [ ] `probe` 0 errors in both formats; one sheet in each format reviewed.
- [ ] Render QA: no unintended freezes, flashes or long blacks; voice within 40 ms.
- [ ] Same duration across 16:9, 9:16 and audio (plus or minus 0.05 s).
- [ ] Light versions and fragments under 29 MB (recompress at crf 23, 4 Mb/s if needed).
- [ ] Closing complete: question to comment, follow line, logotype.
- [ ] A full listen with headphones. Do not claim to have seen or heard what you did not review.
- [ ] Notes in `review-vN.md`, status in the episode record, timings in `timings.json`.

## Measured times (two cores)

| Step | Before | After |
| --- | --- | --- |
| Render 16:9 (3:37) | about 12.8 min | 4.9 min |
| Render 9:16 | about 14.1 min | 5.4 min |
| Final 16:9 and 9:16 | about 12.7 min | 4.6 min |
| Light versions | 7.1 min | 7.1 min (kept: the light version's quality mattered) |
| Fragments (3 parts and 2 Shorts) | about 5.8 min | 2.9 min |
| QA and render QA | 1.6 min | 1.6 + 1.0 min |
| Total from render to delivery | about 54 min | about 27.5 min |

A 5:44 episode: skeleton under 1 s; 16:9 animatic with voice about 6 min; vertical render 7.3 min (23 fps) against about 15 min; fragments 3.7 min against about 22; all deliverables in one command 11.4 min.

## Handoff

Deliver: the final files, light versions, fragments, covers, copy, the evidence (`timings.json`, `qa.json`, sheets) and the code. Mention which format and sound you reviewed. Do not publish or schedule without approval.

When the production environment is remote and the person's computer is far: a bridge that accepts 30 MB per file and 100 MB per call needs the full videos split into 20 MB parts plus a script that rejoins them and verifies SHA-256; a file between 25 and 30 MB may need a different transfer path than smaller ones. Name a new file for every version.
