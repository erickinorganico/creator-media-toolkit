# Setup and pitfalls (Linux sandbox, HyperFrames + Tesseract)

## Setup
- **HyperFrames**: clone the repository (it is also pinned in `vendor/hyperframes`) and run `node skills/hyperframes/scripts/plugin-cli.mjs <cmd>` with `HYPERFRAMES_NO_TELEMETRY=1` and with `PUPPETEER_EXECUTABLE_PATH`, `CHROME_PATH` and `CHROME_BIN` **unset**. Run `browser ensure` first to download chrome-headless-shell: with the system Chrome a frame took 1.5 s, with the headless shell about 0.2 s (seven times faster). Keep GSAP local in `assets/`.
- **Tesseract** (pinned in `vendor/tesseract`): download the `linux-x86_64` release zip, verify its sha256, run `install.sh`, `apt-get update && apt-get install -y mesa-vulkan-drivers` (software Vulkan), `tsrct telemetry disable`. Export with `--encoder-backend external-ffmpeg-command --ffmpeg-path <your ffmpeg>`.
- Order: prepare plate/cut-out -> HyperFrames render -> Tesseract finishing -> export -> join. About 5.5 min per opener.
- To study a reference Short without downloading it: open it in a browser, pause the `<video>`, move it with `currentTime` and draw frames on a `<canvas>` to capture a contact sheet.

## Pitfalls already paid for
- GSAP does not interpolate `clip-path` when numbers carry padded zeros ("24.000%"): write them without zeros.
- A 1 ms `fromTo` placed exactly at a frame time lands one frame late: put it 4 ms earlier.
- The HyperFrames lint rejects animating `letterSpacing`: split into letters and animate `x`.
- Camera-move origin must stay between 45 % and 55 % of the plate or the edge shows.
- `posterizeTime` delays the flash by about two frames; remove it.
- Person segmentation cannot find the subject in seascapes; use a luminance mask (`L - 1.2*b` in Lab, Otsu on the top 70 %).
- ffmpeg: `apad` with `-shortest` inside `filter_complex` never ends; use `apad=whole_dur=...` + `atrim` and `-frames:v`.
- The previous cut had no colour tags; the new one is tagged bt709 inherited from the Tesseract part, and no visible jump appeared at the join.
- The first frame is almost black (the slit starts as a hairline), as in the reference. Pick another frame for covers.
- Ten pieces were batched with per-piece config, about 5.5 min each; blocks of other series were not done.
