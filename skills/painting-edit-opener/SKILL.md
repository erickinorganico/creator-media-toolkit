---
name: painting-edit-opener
description: "Build or rebuild a 3-second vertical hook over a public-domain painting in the 'painting edit' style: a diagonal slit of light opening on a recognisable detail, a black beat, a flash, the full artwork with a keyword emerging behind the subject, and three 4-frame cuts into the body. Built with HyperFrames (composition), Tesseract (finishing) and ffmpeg. Use when a reading or reflection needs a title replaced by a cinematic opener. Experimental: the shipped fast-cut readings open on a dark damage title instead; for that use reading-edit-fast-cut-style."
---

# Painting edit opener (experimental)

A 3.3 s opener (99 frames at 30 fps) that replaces a flat title card. It was designed after a title card was rejected as "boring and generic", using a short-form reference where text enters word by word behind a painting's subject. It was **built and delivered for ten pieces but nobody saw or heard it in motion**, and a later note describes it as the rejected v3 opener while the approved reading style opens on a dark video-damage title. Treat it as a prototype to try, not as the default.

## When to use / when not

Use when a piece is built on one famous painting and its opening line deserves a 3 s hook, and when you can afford the setup of two tools.

Do not use when:
- the piece already opens on speech and damage (see [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md): the voice must speak in the first second; a 3 s silent opener conflicts with that);
- you need a quick prototype: run [painting_opener.py](../../tools/painting-opener/painting_opener.py) (Pillow only) instead of the full toolchain;
- the picture has no clear subject for a cut-out.

## Inputs and tools

- A cleared artwork (public domain, see [public-domain-footage-sourcing](../public-domain-footage-sourcing/SKILL.md)) with a subject or gesture that supports the opening line, in high resolution.
- Author name, source line, the phrase and one keyword.
- [HyperFrames](../../vendor/hyperframes/) for composition/typography/animation (HTML + GSAP); [Tesseract](../../vendor/tesseract/) for finishing and sound layers; ffmpeg for the join; [text-behind-subject](../../tools/text-behind-subject/) for the plate/cut-out logic.
- Workflow overview and tool setup: [workflows/hyperframes-tesseract.md](../../workflows/hyperframes-tesseract.md); Linux setup notes in [references/setup-and-pitfalls.md](references/setup-and-pitfalls.md).

## Structure (3.3 s at 30 fps)

1. **Slit, 0-0.9 s.** Black; a diagonal strip of light opens over a detail of the work (eyes, hands). At 0.5 s it cuts to another detail with the opposite tilt. Author in spaced small caps and the source in italic below. The first detail must be recognisable (a face, a hand), not a texture.
2. **Black beat, 0.9-1.1 s.** Only the author's name.
3. **Flash and work, from 1.1 s.** The artwork at full frame; the camera pulls back with three-layer parallax (plate, text, subject cut-out 5 % larger). The phrase in Light Italic, word by word. The keyword in Black condensed (78 % width) enters as an outline for three frames, fills in the accent colour, and throws two outline echoes.
4. **Three cuts of 4 frames, 2.9-3.3 s**, each with a different move, then into the body with a radial blur.

## Rules

- Put text behind the subject only if there is free sky above it. If the subject covers more than one whole letter, bring the word in front over a darkened lower half. Check that a hidden word does not read as another word (a cover that turned "UNTIE THEM" into "TIE THEM" is the example).
- Size the keyword to about 930 px wide by measuring with the actual font.
- One personal trait per piece, drawn from its theme (lightning, bars, chalk, a ruler, stars, a word that assembles or loosens). Do not reuse the same one in two pieces.
- Only one punch-in zoom: the keyword's. The rest are pull-backs, wipes and cuts.
- Sound proportional to the body's mix: hits peaking near -6 dBFS if the body is a bed for voice (the opener's own mix sat at -23 to -29 LUFS outside the hits).
- The opener is longer than the old title: if the body already has a mix, shift the body's audio by the difference (45 frames in the original) and rebuild the sound on the new timeline.

## Tool split

- **HyperFrames**: three scenes in `compositions/` (slit, hero, cuts) mounted from `index.html`; `lint` must be at zero before rendering (about 23 s per opener).
- **Tesseract**: finishing and assembly: `motionTile` with mirrored edges plus a jitter with JS animators on position, rotation and scale; `radialBlur`, `directionalBlur`, `chromaticAberration`, `glow`, `exposure`; an adjustment layer with `halation`, `grain`, `vignette`; a second layer with the start of the body; audio layers for riser, impacts, clicks, whoosh, downlifter. Export 0-3.8 s and the full audio (about 220 s per opener).
- **ffmpeg / Python**: 9:16 plate with the grade, subject cut-out (segmentation or luminance mask), and the join: opener + body from the frame after the overlap, CRF 19.
- Parameters that worked: chromatic aberration base 0.12, peaks 1.6 (1.5 as a base washes the picture); glow threshold 78, base 0.14; no posterize-time (it delays the flash and desyncs it from the hit).

## Procedure

1. Pick the artwork and two details for the slit; write author, source, phrase, keyword.
2. Prototype with `painting_opener.py` (frames in seconds) and look at every third frame.
3. Prepare the plate and cut-out (rembg fails on seascapes and landscapes: use a luminance mask; check with the per-letter report).
4. Build the three HyperFrames scenes; `lint`; render.
5. Finish in Tesseract; export 0-3.8 s plus audio.
6. Join with the body (CRF 19) and check frame counts: total frames = previous version + the opener's extra duration; compare the body to the previous version with that offset.
7. Review (below).

## Review (pass/fail)

- [ ] Contact sheet of the opener (one frame in three) and a frame-by-frame strip of the keyword hit.
- [ ] The first slit detail is recognisable; the keyword reads at phone size; no hidden word reads as another.
- [ ] Total frames = previous version + the opener's difference; body identical to the old one when shifted.
- [ ] Audio present, LUFS and peak measured; hit peaks near -6 dBFS.
- [ ] The first frame is nearly black (the slit is a hairline): do not use it as the automatic cover frame.
- [ ] Say what was not checked: nobody watched the opener in motion or heard it.

## Proven versus experimental

| Item | Status |
| --- | --- |
| The structure, parameters and pitfalls | **Built and delivered for ten pieces; not viewed or heard.** A later note calls it the rejected v3 opener. Everything here is **Experimental / Not verified**. |
| Replacing an old title card by a longer opener while keeping the body | **Built**, with a frame-count check against the previous version. |

## Worked example (invented)

Painting: a portrait of a scholar; line "Before" + keyword "TIME" (behind the scholar's head, free sky above).
- 0-0.5 s slit at +28 degrees on the eyes; 0.5-0.9 s slit at -28 degrees on the hands holding a book; "A. PAINTER / Portrait, 1650" fades in under it.
- 0.9-1.1 s black with the name; 1.1 s white flash; hero pull-back from 112 % to 100 % over 1.8 s.
- "Before" word by word; at 1.1 s + 0.63 s "TIME" outline (3 frames) -> crimson fill -> two echoes at +0.06 s and +0.12 s.
- 2.9-3.3 s three 4-frame cuts: push to the book, pan across the desk, tilt up to the face; radial blur into the body.
