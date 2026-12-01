---
name: reading-edit-fast-cut-style
description: "Edit a vertical text-on-screen reading (a quote, passage, essay or poem read aloud) as a fast-cut 1080x1920 piece: verbatim words timed to the voice, public-domain paintings plus real archive video, dark video-damage moments, fanned cards, strip and grid mosaics, cut-out collage, 3D-perspective words, text behind the subject, and recorded sound effects. Use for 13-55 s readings and spoken-word edits. For a documentary voice-over with documents and archive montage use vertical-documentary-essay; for a slow painterly look use cinema-collage-style; for one aligned graphic burst use literal-match-cut."
---

# Reading edit, fast-cut style

A "reading" is a short vertical video (13-55 s, 1080x1920, 30 fps) whose on-screen words are exactly the words a voice reads. This is the style that was approved after ten rounds of review on a pilot (a 40 s reading of a philosophy passage). Everything below comes from that pilot, the eight pieces built after it, and the rejected versions that led to it (see [version history](references/version-history.md)).

## When to use, and when not

Use it when the text is the product: a quote, a passage, a poem, an essay paragraph. Words arrive on screen as the voice says them; pictures illustrate each phrase literally; the cut rhythm alternates bursts and holds.

Pick a sibling instead when:
- the voice explains a story with documents, maps and a narrator's argument: [vertical-documentary-essay](../vertical-documentary-essay/SKILL.md);
- you want a slower, film-textured look with a single accent word and a velvet palette: [cinema-collage-style](../cinema-collage-style/SKILL.md);
- you only need a 3-second hook over a painting: [painting-edit-opener](../painting-edit-opener/SKILL.md) (experimental);
- you only need one aligned burst of faces, clocks or globes: [literal-match-cut](../literal-match-cut/SKILL.md);
- you are choosing cuts for filmed footage: [intent-driven-cuts](../intent-driven-cuts/SKILL.md).

## Inputs and tools

| Need | Use |
| --- | --- |
| Text | The author's words, verbatim, with a title. Rights: a public-domain text can run in full. For a text still in copyright use one short quote (about 9-14 words), credited, never half a page. |
| Voice | A recorded or cloned read. Build the edit first on a silent timeline of phrase cues, then re-time it to the real voice (step 8). |
| Word timings | Any ASR with word timestamps (for example faster-whisper `small`; do not feed it the script as a prompt, a prompt made it skip half of one take). |
| Pictures | Public-domain paintings and objects (The Met Open Access, CC0), NASA-authored photos. See [public-domain-footage-sourcing](../public-domain-footage-sourcing/SKILL.md). |
| Real video | Public-domain archive clips (Moving Image Archive, archive.org, NASA). Most are 320x240: use them in a strip, band, TV set, gate or grid. |
| Composition | [HyperFrames](../../vendor/hyperframes/) (HTML + GSAP, one sub-composition per scene; registry components `match-cut`, `cut-the-curve`, `caption-parallax-layers`, `paper-collage-reveal`, `freeze-frame-dressing`, `ordered-dither-pass` are worth reading for their mechanics) or any frame-by-frame compositor (Pillow, canvas) that writes numbered frames. |
| Native text-behind shots and sound layers | [Tesseract](../../vendor/tesseract/) (`tesseract-motion`, `tesseract-video`) or any editor with layers, plus [text-behind-subject](../../tools/text-behind-subject/). Optional; without it composite the shot with the script. |
| Textures and finishing | [video-damage-and-print-textures](../video-damage-and-print-textures/SKILL.md), [damage_overlay.py](../../tools/video-damage/damage_overlay.py), [finishing_pass.py](../../tools/video-damage/finishing_pass.py), [ffmpeg-skill](../../vendor/ffmpeg-skill/). |
| Aligned bursts | [match_cut_align.py](../../tools/match-cut-align/match_cut_align.py). |
| Cue sheet | [templates/reading-edit/cue-sheet.csv](../../templates/reading-edit/cue-sheet.csv). |

The original production kit (about 130 KB of Python) is private. [references/kit-architecture.md](references/kit-architecture.md) describes every technique it contained so you can rebuild it on your own engine: data model, helpers, native shots, finishing, QA.

## Non-negotiable rules

1. **Verbatim.** Every word of the text appears once, in order, where it is spoken. Only the title (before the first phrase) may repeat a word.
2. **Literal pictures.** What is on screen is the thing the words name at that moment. If a picture needs an explanation, change the picture (a classical nude was replaced by a sculptor's hand on clay for the phrase "was made").
3. **One typeface family.** The approved piece used a single geometric sans (SemiBold for running words, Black Italic for emphasis). Choose yours and keep it.
4. **Accent colour once.** Only the last word of the piece takes your accent colour. Never the formula "small text plus ONE BIG ACCENT WORD" repeated across the piece (it was rejected).
5. **No repeats.** Never repeat a painting in one video (a detail of the same work is fine) and never repeat a word on screen.
6. **No generated media** for this style: public-domain or licensed material only, with credits written down.
7. **Nothing is published without the owner's approval.**

## The four rhythm rules (from the review that approved the style)

1. At most **two match cuts** per piece (8-10 images at 3-4 frames each). Twelve bursts in one piece felt heavy and was rejected.
2. **Real video for about a quarter of the duration**, in several short moments. Under a quarter feels like a slideshow; 33-50 % read well in the batch.
3. **At least two dark-background moments with video damage**, the heavy hits landing on words.
4. **Text changes zone** from shot to shot: top-left, right-aligned, bottom, centred on a strip, in an arc over cards, in perspective.

Holds are still frames with a texture change and a 3 % drift, never slides or zoom bumps.

## Procedure

1. **Plan the timeline from phrase cues.** Fill the cue sheet: frames per phrase, one device per phrase, where the two match cuts, the video quarter and the dark moments go. Inside a phrase put one word every 9-12 frames. The last word lands on the closing beat and holds with the credits.
2. **Pick devices by meaning, never the same twice in a row.** Catalogue and build numbers in [references/devices.md](references/devices.md). Summary:
   - list of three: fanned cards + words on an arc;
   - plural noun or repeated object: match cut (max two per piece);
   - the past, time, labour: old-film gate (yellow words, once);
   - possibilities, "all", "common": five-strip or 2x2 mosaic;
   - an abstract turn: dark type-led hold with damage on each entry;
   - imagination, prejudice, masks: cut-out collage on a painting;
   - a triad of adjectives: CRT TV + 3D-perspective words;
   - emphasis without zooming: filter holds (grain, line screen, halftone, negative, 1-bit, 2-frame slice glitch);
   - title word and last word: text behind the subject.
3. **Source.** Search two or three phrasings per image, collect twice what you need, make a labelled contact sheet and look at it before choosing (see public-domain-footage-sourcing). For portraits and circles run `match_cut_align.py detect --debug` and check the drawn eyes and circles.
4. **Build the picture track.** One scene per sub-composition. Compose every shot as a full 1080x1920 still or frame sequence so any filter can run on it. Words enter with a 1.06 to 1 pop over 2 frames on a picture cut and leave first-in first-out (or smeared, `scaleX 2.6`, blur 16 px, 2 frames). Snapshot 8-16 frames, look, fix legibility and framing, then render (about 3 minutes for 40 s on two CPUs).
5. **Native shots (at most three).** Title word, one mid-piece idea, last word. Build plate + word + cut-out with [text-behind-subject](../../tools/text-behind-subject/) (or Tesseract layers), run the per-letter report, then splice the clips over the render's frame ranges. Rules: the subject may hide the lower part of one or two letters, never the stroke that tells letters apart (the leg of an R, the bar of an E, the tail of a Q); a pale plate needs `--dark 0.6`; seascapes need a luminance mask because person-segmentation fails on them; a hat over the foot of an L turned FALLIBLE into "FAIIBLE", so prefer no overlap to a wrong word.
6. **Finish in one ffmpeg pass** over the spliced video with `finishing_pass.py`: highlight glow (0.22), 1 px red/blue fringe with 6 px bursts for 0.1 s on emphasised words, 4-frame flash from 0.16 on section starts, grain 7, vignette. Cap the bitrate (`-maxrate 10000k`).
7. **Sound**, from the marks list (cut times, match-cut images, popped words, emphasised words, heavy damage hits, section starts). See [references/voice-and-sound.md](references/voice-and-sound.md): recorded effects present through the whole piece, level per category, music bed levelled to the same loudness in every piece.
8. **Re-time to the voice.** The voice is the clock. Get word timings, slow the take slightly (0.88-1.0) and open pauses at punctuation (comma 0.30 s, semicolon 0.42 s, full stop 0.62 s), then re-time the finished video phrase by phrase so each phrase starts on screen when the voice starts it. Cap the speed-up at 1.5x per phrase; if more is needed, open the pause after that phrase. Stretch the title section so the spoken title fits. Rebuild the sound on the new timeline; never time-stretch the music. The video starts with someone speaking: the voice reads the title in the first second; a silent title is not a hook.
9. **QA the final MP4** and look at the contact sheet (below).
10. **Deliver**: MP4, contact sheet, a decisions file (what each section shows, credits with links, what was not checked), credits, and the source project.

## Text system

- Safe zone x 112-968, y 288-1320; keep the right edge under x = 900 below y = 1000 (platform overlays). Check the current overlays of your destination.
- Running words 96-140 px; emphasised 150-176 px; 3D words 236-340 px with `rotateY(+-30deg)` (perspective shrinks letters, so raise the size and keep the turn at 30 degrees).
- White on busy picture: dim or negative-invert light images to a mean luminance of about 66/255, or place the word on a flat zone. No plate and no dark veil: legibility comes from size, a soft glow and placing the word on a smooth area.
- Burst words enter on a frame where the image changes, not mid-image. Leave at least 60 px between spread words (two yellow words touched and read "suepoca").
- Words behind the subject: the subject hides at most one or two letters; split a long word at both sides of a head when needed.

## Sound (summary)

Soft synthesised clicks and pops were rejected ("better sound effects throughout the video"). Use recorded effects (a free sound-effects licence such as Mixkit's) and keep them present from start to end: opening tape rewind and a deep hit on the title word; a whoosh into every scene and a short impact on section starts; a camera shutter on each match-cut image; a soft typewriter key on words (at least 0.11 s apart); a heartbeat-style impact on emphasised words; a static or glitch burst on every heavy damage hit; a riser into the last word and a trailer hit on it. Trim each sample to its attack, align its peak to the cut (one frame after the image), normalise, then set levels per category: hits -5 to -9 dB, whooshes -11, shutters -13, keys -22. Details in the reference.

## Review (pass/fail)

Run on the final MP4, not the preview.
- [ ] Frame count equals the plan; zero black frames (mean luminance < 6) except an intended fade.
- [ ] Every planned cut shows a visible change (mean absolute difference between neighbouring frames >= 1.0 at 108x192).
- [ ] Longest still stretch (difference < 0.25) is no longer than a hold (about 10-14 frames) except the closing hold.
- [ ] Count match cuts (<= 2) and seconds of real video (about 25 %, 33-50 % acceptable).
- [ ] No device twice in a row; text zone changes between consecutive shots.
- [ ] Contact sheet, one frame every 0.5 s: read every frame, each word readable against what is behind it, each picture literal, each painting used once, accent colour used once.
- [ ] Sync sheet: one frame 0.2 s after every phrase start; the first word of the phrase is on screen.
- [ ] Loudness: -20 to -19 LUFS on the silent-voice version (it is a bed for the voice), about -14 LUFS with the voice; true peak below -1 dBTP (peaks of -2 to -3 dBTP were measured on pieces with hot beds: lower the bed when the voice goes on).
- [ ] Credits cover every source; archive clips carry a rights note ("public domain according to the archive; not verified clip by clip").
- [ ] Say what was not checked (nobody watched it at speed, nobody heard the mix) in the decisions file.

## Proven versus experimental

| Technique | Status |
| --- | --- |
| Rhythm rules, device catalogue, text system, damage recipe, filter holds, fanned cards, five-strip mosaic, CRT + 3D words, cut-out collage, text behind subject, old-film gate | **Approved** on the pilot after the tenth round ("I like it"). Pilot not watched by an independent critic in this version; earlier critic rounds on v7 and v8 scored 6.4-7.4 out of 10 against a bar of 8.5 and were not met. |
| Eight further pieces in the same style | **Built and machine-checked**, contact sheets looked at; none watched at speed or listened to. |
| Voice re-timing phrase by phrase, recorded sound-effect set | **Built**; sync verified by frames, loudness by measurement; mix not listened to. Pronunciation and effect volume need human ears. |
| Kit improvements made after the batch (automatic bed levelling, peak limiter, keeping native shots on rebuild) | **Tested on the pilot only.** |
| Burst-heavy grammar (twelve match cuts, 170 shots of 0.1 s or less), all-painting palette, slow push-ins on every shot | **Rejected** in earlier versions. Do not repeat. |
| Painting-edit opener as a 3 s title | **Not verified** as superior; the shipped pieces open with a dark damage title instead. |

## Worked example (invented)

Passage: three sentences about habits, 28 s, 840 frames at 30 fps.
1. Title "Habit" on blue-black with heavy damage for 12 frames; a native shot puts HABIT behind a craftsman's head; the voice reads the title at frame 0.
2. "We are what we repeatedly do": portrait hold with grain, words top-left, one word every 10 frames.
3. "excellence, then, is not an act": fanned cards (three tools) with words on an arc, one card every 11 frames.
4. "but a habit": match cut 1 of 2, ten hands holding tools at 3 frames each, shutter on each image, last picture on the key word.
5. Archive clip of a loom in an old-film gate with three yellow words spread wide (the one yellow moment).
6. Dark damage hold, abstract phrase, words in perspective on the right.
7. Last word in the accent colour behind the subject; credits fade in 0.5 s later and stay 3 s.
Total video: 7 s (25 %); two dark-damage moments; zero repeated devices in a row.
