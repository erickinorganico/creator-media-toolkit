---
name: literal-match-cut
description: "Build, by code, a graphic match cut of aligned public-domain pictures (circles such as clocks and globes, faces aligned on the eyes, or cut-out objects) whose content is literally what the voice says, timed so the last picture lands on the key word; or review a match cut that does not fit its text. Includes a portable aligner with optional OpenCV detection. Use for 1.5-3 s bursts of 8-16 pictures; max two per video. For choosing other kinds of cut use intent-driven-cuts; for a whole fast-cut reading use reading-edit-fast-cut-style."
---

# Literal match cut

A match cut is a quick series of pictures in which the same motif lands at the same point and the same size. It works when **what you see is exactly what is said**.

## The rule that is never broken

Every picture in the series is, literally, the thing the voice names at that moment.
- "the clock runs" -> only clocks. No plates, mirrors or medallions, even if they are round.
- "you are going to die" -> old portraits that end on a skull.
- Never a word that denies the picture: "NOBODY" over a row of faces reads backwards.

Real failure: a "time passes" match cut with 14 round museum objects, only 3 of them clocks, was marked wrong by the owner. Its correction: 16 old portraits ending on a skull on "you will die", and 11 clocks (only clocks, no museum labels in frame) during "the clock runs in both", the last one stopping and losing colour on "on pause".

## When to use / when not

Use once at the start as a hook, or once mid-piece for a plural noun ("the men", "the objects", "the world"). **At most two per video**: twelve bursts in one piece made it heavy and it was rejected. Pick [intent-driven-cuts](../intent-driven-cuts/SKILL.md) for other cut types, and [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md) for the whole piece.

## Inputs and tools

- Candidate pictures (twice what you need), public domain only: The Met Open Access (`https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&isPublicDomain=true&limit=14&q=...`; the old `/v1/search` was retired; use `primaryImageSmall` to review and `primaryImage` for the final), Wikimedia Commons (PD/CC0; the API returns 429 often: few requests, slowly), Internet Archive, Library of Congress, Smithsonian Open Access, Rijksmuseum, NYPL, NASA Image Library, National Gallery of Art, Europeana. Do not script the Art Institute of Chicago (it blocks automated downloads). Details in [public-domain-footage-sourcing](../public-domain-footage-sourcing/SKILL.md).
- [tools/match-cut-align/match_cut_align.py](../../tools/match-cut-align/match_cut_align.py): detect, align, render frames, strip, timing. Python 3.10+, Pillow, numpy; OpenCV optional for `detect` (otherwise write the geometry file by hand).
- ffmpeg to encode; HyperFrames registry component `match-cut` and `text-match-cut` (in [vendor/hyperframes/registry/components](../../vendor/hyperframes/registry/components/)) if you prefer to build the mechanics in HTML.

## Procedure

1. **Pick the phrase.** One idea, 1.5-3 s of voice. Note the word where it starts and the word where it ends.
2. **Define the motif and the final picture.** The motif is the noun in the phrase. The last picture carries the punch line (the skull, the clock that stops) and holds 1-2 s.
3. **Collect candidates**, twice as many as you need, public domain only.
4. **Filter by title, not only by shape.** Keep pieces whose title contains the motif (`watch`, `clock`). Make a contact sheet and remove: photos with the museum's label in view, painted boxes that hide the dial, pieces where the motif is not recognisable within 3 frames.
5. **Detect the motif**, and look at the drawn result before continuing.
   - Circles: `cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT_ALT, 1.5, minDist=200, param1=200, param2=0.9, minRadius=0.2*side, maxRadius=0.52*side)` on the image reduced to 400 px (the tool does this: `detect --mode circle`).
   - Faces: the frontal-face Haar cascade (`haarcascade_frontalface_default.xml`, from the OpenCV repository; the tool can download it with `--download-cascades`) plus the eye cascade; discard images with 0 or more than 1 face; keep the eye pair that is level and about 190 px apart on the 400 px face crop.
   - Other objects: a segmentation mask (rembg/u2net) and its box.
   Draw the circle or box on each thumbnail (`--debug sheet.jpg`) and reject wrong detections by eye.
6. **Align.** Scale each picture so the motif has the same size and paste it so its centre lands at the same point. Vertical 1080x1920: circles centre (540, 800-820), radius 330-390; faces eyes midpoint (540, 700-740), eye distance a ramp (150 -> 260 px) that never decreases and is raised to the smallest value that makes the picture fill the frame (so a face never appears to shrink). Fill what is missing with the picture's own **border colour** (not a blurred copy) and feather the pasted edge; for circles add a radial spot so the photo rectangle never shows. Objects: cut out on a flat saturated colour that changes per image.
7. **Order**: from strangest to most recognisable; the last two must look alike.
8. **Timing**: 2-4 frames per picture at 24-30 fps (3 for a 2.3 s phrase of 16 portraits). Spread the series so it ends exactly on the key word: `step = (t_key - t_start) / n` (`match_cut_align.py timing`).
9. **Text**: one accompanying line (on an arc around the circle, or below the face; arc letters rotate by -(angle + 90)). The key word enters with the last picture.
10. **Sound**: a camera-shutter click per picture (about -13 dB, peak one frame after the image) and a low hit on the last picture.

## Review (pass/fail)

- [ ] Strip of every frame in the series: each picture is the motif that is named.
- [ ] The motif stays put (no jump over about 10 px between pictures); `render --verify` re-detects circles and reports the deviation.
- [ ] The last picture enters on the right word (check the frame at the word's start).
- [ ] No museum label, watermark or measuring ruler in any picture.
- [ ] The accompanying text does not contradict the pictures.
- [ ] Credits list every piece with a link.

## Proven versus experimental

| Item | Status |
| --- | --- |
| Literal rule, two-per-piece limit, alignment numbers, ordering, shutter + hit | **Corrected from a real failure and built into drafts**: the rule and numbers; the two-match-cut limit came from an explicit rejection of a burst-heavy version and was kept in the approved pilot. Not watched at speed by an independent viewer. |
| Face series that never shrinks (`iod = max(ramp, previous, minimum)`) | **Proven** in the approved pilot (8-15 portraits per series). |
| Globe/sphere match cut with only 1 true terrestrial globe among 5 (the museum has few) | Worked but compromised; **choose motifs the collection actually has**. |
| `match_cut_align.py` | **Tested here** on synthetic circles and faces (detection of circles, rendering, strip, timing; face detection runs and rejects non-faces). Not tested on real museum photographs. |

## Worked example (invented)

Phrase: "the clock keeps running" (2.4 s, key word "running" at 1.9 s).
1. Search a museum collection for `clock`, `watch`; keep 14 pictures whose titles contain those words; contact sheet leaves 11.
2. `match_cut_align.py detect --mode circle clocks/*.jpg --out geo.json --debug det.jpg`; delete two wrong circles in `geo.json`.
3. `match_cut_align.py timing --start 0 --end 1.9 --n 11 --fps 30` -> 0.173 s each (5 frames) -> too slow; use 8 pictures at 2 frames plus the last held, or start earlier.
4. `render --geo geo.json --mode circle --radius 370 --center 540,810 --spot --per-image 2 --video cut.mp4`, then `strip`.
5. Shutter click per picture; low hit and the word "RUNNING" on the last, a clock whose hands have stopped.
