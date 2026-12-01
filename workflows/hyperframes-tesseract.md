# HyperFrames, Tesseract, and FFmpeg

Use HyperFrames for HTML and GSAP scenes, Tesseract for editable timeline finishing, and FFmpeg for media preparation and export checks. Keep project assets and exports in the job folder.

```sh
python scripts/sync_upstream.py --only hyperframes tesseract ffmpeg-skill
```

Follow the installation instructions in each pinned source for its runtime. Record the actual CLI versions in the production brief.

1. **Prepare media.** Confirm the target frame size and frame rate, normalize plates where necessary, and prepare subject masks. Keep extra image area beyond the canvas for camera moves.
2. **Compose in HyperFrames.** Build one subcomposition per scene, with a main composition that sets the timing. Lint the scene and render a short preview at the delivery frame rate. Inspect sampled frames for transitions that land a frame late.
3. **Finish in Tesseract.** Import the rendered segments, maintain editable plate, text, subject, and audio layers where needed, and add restrained finishing effects. Use the installed CLI's help to select an encoder available on the host.
4. **Verify the output.** Use FFprobe to check video and audio streams. Inspect masks, caption legibility, cuts, and audio timing on the exported file. Record the render settings and follow [delivery QA](delivery-qa.md).

For type behind a subject, keep the distinguishing parts of the letters visible. For long camera moves, test the extremes of the transform for exposed edges. For edits driven by a sound hit, verify alignment frame by frame in the export.
