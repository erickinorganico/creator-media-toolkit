# Delivery QA

Check the exported file at normal speed and inspect the frames around cuts, caption changes, and camera moves.

- [ ] The opening is legible on a phone and the promised result appears in the video.
- [ ] Titles, captions, names, numbers, and pronunciation are correct.
- [ ] Captions stay readable with platform overlays and remain in sync.
- [ ] Cuts and camera moves have no stray frames, exposed edges, or unintended flashes.
- [ ] Dialogue stays intelligible over music and effects. Check the final mix for clipping.
- [ ] The export matches the target aspect ratio, resolution, frame rate, and playback requirements.
- [ ] Cover, captions file, and asset credits match the final video version.

An optional local metadata check with FFprobe:

```sh
ffprobe -v error -show_streams -show_format output.mp4
```

Package the final video, cover, captions, credits, and a short review record with the export version and checks performed.
