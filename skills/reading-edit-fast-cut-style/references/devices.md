# Device catalogue with build numbers

All numbers are for 1080x1920 at 30 fps and come from the approved pilot and the pieces built after it. "Frames" are 30 fps frames. Use the device the meaning asks for; never the same one twice in a row.

## 1. Title on dark + damage (first second)
- 12-14 frames of blue-black (`rgb(10,11,16)` with a soft radial lift and scan lines: every 4th row x0.74, the next x0.87) with heavy damage on frames 0, 6 and 11 (three frames each, see [video-damage-and-print-textures](../../video-damage-and-print-textures/SKILL.md)). The title word lands, then the first native text-behind shot or a strong portrait.
- A white title over a burst of light images is unreadable. Always put the title on dark.
- The voice reads the title in this first second.

## 2. Text behind the subject (native shot)
- Plate: the picture cropped to 9:16 and graded; if the word needs room above the head, extend the top of the picture with its own edge colour (soft ramp, 0.3 or more of the height; under 0.3 can leave a visible band on paintings with a dark top edge).
- Word: Black Italic, vertical stretch 1.6-1.9, tracking about -0.02 em, sized to <= 800-930 px wide.
- Cut-out: segmentation mask (people/objects) or luminance mask (seascapes, dark masses against sky: `L - 1.2*b` in Lab, Otsu on the top 70 %). Push alpha on white clothing, which comes out half transparent. Cut-out 1-5 % larger than the plate for parallax.
- Small words in front of everything, in the running-word style.
- Read the per-letter report of `text_behind_subject.py`. Fail if a distinguishing stroke is hidden. In the last shot keep the big word <= 800 px wide and small words at x >= 180 so the closing scale-up (110-112 % once the credits start) does not grow the cut-out over the word.
- Use at most three per piece: title word, one idea, the last word.

## 3. Match cut (max two per piece)
- 8-10 images at 3-4 frames each (a spoken 2.3 s phrase = 3 frames per portrait). Use [match_cut_align.py](../../../tools/match-cut-align/match_cut_align.py).
- Faces: eyes at (540, 700-740), same eye distance ramp, sorted by the smallest eye distance that makes the picture fill the frame, and `iod = max(ramp, previous, minimum)` so the face never shrinks. Fill with the picture's own border colour.
- Circles: centre (540, 800-820), radius 330-390, radial spot so the photo rectangle never shows.
- Objects: cut-out object centred on a flat saturated colour that changes per image; never cream (white text is unreadable).
- Camera shutter on each image, a low hit on the last, last image on the key word. Literal pictures only.

## 4. Fanned cards + words on an arc
- Black with fine dust (about 90 specks, 2 px, grey 60-170).
- Three cards 400x590 at (180,570) rot -13, (345,530) rot 2, (505,580) rot 15; one pops in every ~11 frames, already rotated: opacity on in 1 ms, rotation +8 deg -> final and scale 1.12 -> 1 over 0.1 s `power3.out`. Grain 0.35 on the card pictures.
- Words land along an arc above the cards, one per card, heights about 430 / 350 / 296; one bigger word (128 px) in a bottom slot at y about 1190, centred, replaced as the sentence grows.
- Portrait cards: crop the portrait so the head fills the card (`cover=1.0` for a bust; a larger cover gave only eyes).

## 5. Old-film gate
- Black-and-white footage in a rounded gate (radius 64, inset 34, blurred) with a vignette `1.12 - 0.5*d^2.2`; band at y about 555, 1080x810 for 4:3 footage.
- Per frame: autocontrast, 0.8 px blur, contrast x1.18, flicker gain 0.80-1.08, noise +-15, up to three vertical scratches (75 % of frames, +-3 px jitter), 2-6 dust blobs, vertical weave -3..+3 px, tone (1.0, 0.98, 0.93).
- Yellow `#F6D420` words spread across the band (leave >= 60 px between them). Once per piece. Good for time, the past, work.

## 6. Five-strip mosaic
- Five strips 1080x336 with 8 px gaps starting y = 104, appearing out of order 3, 2, 4, 1, 5 (frames 0, 6, 12, 18, 24) on dark. Footage strips get a pixel grid (k 0.35); paintings a line screen.
- The word sits on the middle strip and is replaced word by word; on the key word all five strips show the same footage.
- Good for "common", "all", repetition.

## 7. Grid mosaic of video (2x2 or three columns)
- Tiles fill one by one, a new tile every 9 frames. Good for "possibilities", variety.

## 8. Cut-out collage on a painting
- A full-frame classical painting; polygonal paper cut-outs (random 6-gon, 0.42-0.5 of the box, 4 px cream edge, drop shadow offset (10,14) blur 12) of other portraits' faces pasted over the heads, one every 6 frames; finish on a dither hold.
- Face crop box: width 3.3 eye distances, height 4.1, centred 0.42 above the eyes.

## 9. CRT set + 3D words
- Picture in a rounded TV (radius 0.09 of the width, aspect 1.24, scan lines x0.62 / x0.8, vignette, soft blue glow). Step the set's scale up in 5 jumps (0.40, 0.52, 0.64, 0.76, 0.86) instead of a smooth zoom.
- Words in CSS perspective at three depths: front-left (`perspective(1000px) rotateY(30deg) rotateZ(-8deg)`, 236 px), blurred inside the screen (drawn into the picture before the TV treatment, Gaussian 3.2 px, alpha 215, so it sits under the scan lines), front-right mirrored (`rotateY(-30deg)`, `transform-origin:100% 50%`, up to 340 px).

## 10. Dark typographic
- A painting dimmed to 24-30 % brightness and 35 % saturation with scan lines, words spread across the frame, damage on each word entry. For abstract phrases that have no picture.

## 11. Filter holds
- One picture held while the texture changes: grain -> line screen -> halftone -> negative -> 1-bit, with a 2-frame slice glitch between two states. 3 % drift over the hold. One texture change per hold, two at most; never the same texture on consecutive shots. Negative then multiply brightness by 0.72 to keep white text readable. 1-bit tinted cyan on black reads as a terminal.

## 12. Video as image sequence
- Extract n frames at 30 fps already cropped and scaled (`ffmpeg -i clip -ss T ... -vf "fps=30,crop=...,scale=W:H"`; `-ss` after `-i` for old derivatives that decode garbage when seeked). Slow a short clip with `setpts=PTS/0.5`-style or repeat frames; compress a time-lapse with `setpts=PTS/4`.
- Skip 0.3-0.5 s: many clips open on a fade from black (seven near-black frames slipped into one render and were only found in QA).
- Slow a clip to half speed when its subject grows out of frame at the end.
- Low-resolution footage always gets a treatment (grid, old film, 1-bit, strip, TV); never raw full-bleed.

## 13. Window on window
- A system-style window (rounded bar with three dots, drop shadow) holding a still, stacked over a held portrait for "a man like this".

## Colour
Original colour lifted plus one flat saturated tint per image in bursts (yellow, green, blue, sepia, cyan, mono, violet duotone ramps). Avoid three brown frames in a row; raise exposure and saturation rather than the dark old-master palette.
