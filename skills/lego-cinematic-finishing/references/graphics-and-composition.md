# Graphics and composition notes

## Pipeline that worked

1. A scripted browser compositor renders the front layer (graphics, subtitles) and the behind layer (text) as PNG sequences with alpha. Use a timeline file loaded as a script (a `fetch` of a local file fails under `file://`).
2. Combine: behind x (1 - mask x 1.15) under front, then encode short VP9 yuva420p clips of 20 s (crf 30) and overlay them on the cut with `eof_action=pass` and `setpts=PTS-STARTPTS+t/TB`.
3. For animation libraries: do not put a CSS transform for centring on an element you also animate in y; set the anchor with the library (`xPercent`, `yPercent`).
4. ffmpeg 8 removed `-filter_complex_script`: pass the graph inline.
5. A Blender script must detect a local test mode with its own flag, not with `len(sys.argv)`.

## Mask-to-frame mapping when the cut is sped up

If the master is the cut sped up by 1.15: a master frame n corresponds to p = round(n * 1.15) frames of the unsped cut; then the shot frame is `1 + 2*round(from*12) + 2*((p - t0*24)//2)`. Render masks only for those frames.

## Legibility search (what text_behind.py automates)

Try sizes from 380 px down to 96 px and grid positions against the union of the masks of every frame of the event. Require at most 14 % of the letters covered and about 8 % for the effect to register, prefer positions near the head. Base of the text about 30 % below the subject's top line, so the head covers only the lower strip of the letters.
