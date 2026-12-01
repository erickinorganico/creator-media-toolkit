---
name: vertical-documentary-essay
description: "Cut a recorded voice-over (video essay, reflection, social critique) into a 9:16 documentary essay in HyperFrames: very fast cuts locked to the voice, the narrator's phrase assembling word by word on black, giant uppercase words over footage, archive-photo montage and print collage, documents with a yellow highlighter, notification and system-window graphics, a pixel-art gag, warm flashes between sections, yellow subtitles, a teal-and-amber documentary grade, a documentary music bed and about 1.4 sound effects per second. Use when the voice already exists and the picture must argue with sourced evidence. For a text read verbatim on screen use reading-edit-fast-cut-style; for a 15-60 s quote with paintings use epic-vertical-essay."
---

# Vertical documentary essay

Turn a finished narration into a 100-second-class vertical essay: 12-16 sections of 5-15 s, each built from one device, cut on the words. The reference project was 100.9 s, 1080x1920, 30 fps, 15 sections, about 140 sound effects, a yellow-caption track and a warm-flash accent track.

## When to use / when not

Use when the narrator argues (opinion, reflection, critique) and the picture should prove, illustrate or joke along with each idea: archive photos, a document with the sentence highlighted, a phone with notifications, a pixel-art gag.

Pick a sibling when:
- on-screen words must be the read text itself: [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md);
- the piece is a 15-60 s quote on paintings and real footage with a turn on black: [epic-vertical-essay](../epic-vertical-essay/SKILL.md);
- calm film-textured collage: [cinema-collage-style](../cinema-collage-style/SKILL.md);
- plain editorial cut decisions: [intent-driven-cuts](../intent-driven-cuts/SKILL.md) and [fast-paced-retention-editing](../fast-paced-retention-editing/SKILL.md);
- a data-story in black with a white line: [premium-black-data-video](../premium-black-data-video/SKILL.md).

## Inputs and tools

- A mixed narration (WAV/MP3) or a video with the voice. **The voice mix is not touched**: it sits in its own audio element at volume 1, intact from start to end.
- A transcript with per-word timings. Everything is cut on those words.
- Optional: an SRT, the script, supplied images.
- [HyperFrames](../../vendor/hyperframes/) for the composition (read its `hyperframes` contract skill first; the contract wins over anything here) and its media-use skill for footage, grade and sound. Workflow: [HyperFrames + Tesseract](../../workflows/hyperframes-tesseract.md).
- [templates/vertical-documentary-essay/kit.css](../../templates/vertical-documentary-essay/kit.css) (shared CSS classes) and [grade-documentary.json](../../templates/vertical-documentary-essay/grade-documentary.json).
- Sound: a sound-effects renderer or recorded samples (the reference used a procedural SFX kit; any library works), plus a music bed. See [references/sound-bank.md](references/sound-bank.md).
- Footage: archive photos and public-domain art from Wikimedia Commons (CC0, PD, CC BY, CC BY-SA: record author, licence and link of each in `assets/CREDITS.md`). Missing footage may be generated (muted, 5 s, no text or marks), and then declared as a "reconstruction" in the credits; quotes that are paraphrases are labelled as paraphrases.

## Project structure

- `index.html` root, 1080x1920, 30 fps, `data-duration` = end of the last section. Only hosts:
  - track 1: one section per idea (5-15 s, normally 12-16 sections in about 100 s), chained with no gaps;
  - track 2: `accents` overlay of flashes, full duration, z-index 40;
  - track 3: `captions` (`data-track-kind="captions"`), z-index 50;
  - audio: track 0 final mix (voice), track 4 music, tracks 5-6 effects (`sfx-000`, `sfx-001`, ...).
- Section boundaries fall on the start of a phrase in the transcript. Short id prefix per section (`op-`, `hi-`, `sy-`...). Every timed element written in the HTML with a stable id.
- Per tween: `immediateRender:true` on `fromTo`; first line of each timeline `tl.to({},{duration:D},0)` to fix the scene duration.

## Visual grammar

Black base. Palette: white, black, highlighter yellow `#f6e04a`, subtitle yellow `#ecd828`, paper `#f4efe2`/`#f3efe6`, badge red `#f03e3e`, halo cyan-lilac-pink `#b8eef7 -> #d9b3f2 -> #f6c4ee`, warm flash `#fff6e6 -> #ffe2b8 -> #f3b878`.

Type: narrator phrases Plus Jakarta Sans 600, 44-45 px, white, `letter-spacing:-.02em`, one line, centred; impact word Montserrat 900, 100 px, uppercase, white with a soft shadow, over footage; documents and books EB Garamond or Playfair Display italic; game gag Press Start 2P in a blue box `#24466b` with a gold border; subtitles Roboto 500, 50/62 px, `#ecd828`, thin black shadow, `top:1480px`, 900 px wide, 2-5 words per block (on light backgrounds add a discreet dark backing).

Grade on **every** photo and video with [grade-documentary.json](../../templates/vertical-documentary-essay/grade-documentary.json) through the renderer's grading feature, never CSS filters.

## The twelve devices, in the order they usually appear

Full numbers, easings and timings per device in [references/devices.md](references/devices.md).

1. Flash opening: 3 shots of 0.13-0.27 s before 0.67 s (macro of the subject, object, texture), each with a slow scale; then black.
2. Phrase that assembles: on black, the narrator's phrase accumulates word by word at the exact rhythm of each word; one clip per state; reset when the idea changes.
3. Archive montage: full-screen photos/videos cut about every 0.5 s with alternating slow zooms (1.00 -> 1.08, 1.08 -> 1.00), linear.
4. Giant word over footage: one video per word (1.2-1.3 s) with an uppercase word on top.
5. Document with highlighter: paper enters from below (`y:260, rotation:6 -> y:0, rotation:-2` in 0.55 s `expo.out`), slow push-in to 1.18; the highlight grows 0 -> 100 % in 0.45 s on the spoken word.
6. Print collage: 5-6 paper-framed photos from the edges, one every 0.22 s, around a central phrase.
7. Phone / to-do: hand-held phone footage, a list sliding, sticky notes falling, a red badge popping.
8. Notifications: OS-style cards in the corner, one per phrase, written as the narrator's messages to themselves (never real emails).
9. Pivot: cut to full black with an SVG stroke drawing (0.8 s) and one word popping (`scale 0.2 -> 1.15`, `back.out(3)`) then flying to `scale 7` (`power3.in`) over a radial halo.
10. Light window with halo: a white window with traffic-light bar on the cyan-pink glow; a player with a progress bar, a portrait entering `scale 1.3 -> 1`, a book rising rotated.
11. Satire: cut-out photo-montage cards (`scale .82, y 40 -> 1, 0`, `expo.out`) over a slowly rotating background (0 -> 25 degrees linear) with stickers (`back.out(3)`).
12. Close: white background, one small central object (generated CGI in slow motion), black serif text at the sides and the channel name; optionally a 3D gallery before it (pedestals with themed objects, a tilted camera that levels).

Do not repeat a device in adjacent sections.

## Rhythm

- A cut every 0.4-1.3 s while enumerating; 2-3 s shots only when the voice rests on an idea.
- Every entrance lasts 0.22-0.6 s; camera moves last as long as the shot and are linear. Easings: `expo.out` for entrances, `back.out(2-3)` for pops, `power1.in`/`power3.in` for exits, `none` for cameras.
- **Accent flashes**: a full-screen warm radial at each strong section change, `opacity 0.4-0.9 -> 0` in 0.28 s `power2.out`; about 8 in 100 s, not on every cut.

## Sound

- Music: documentary strings and piano, restrained, under a voice, about 100 s, volume 0.55 with frequency carving against the voice (strength 0.8); it drops at the pivot and fades at the end.
- Effects: about 1.4 per second (about 140 in 100 s), each in its own audio element on tracks 5-6, aligned by its peak with the cut or entrance. Bank, levels and when each plays in [references/sound-bank.md](references/sound-bank.md). Review the mix with a timeline and critique pass; the voice stays above everything.

## Procedure

1. Read the transcript and split it into sections by idea; write next to each the device it uses, avoiding the same device in adjacent sections.
2. Gather material (Commons first, then generated, labelled) and credits.
3. Build section by section in `compositions/` with the kit CSS and times taken from the words.
4. Subtitles from the transcript (a captions tool, or hand-written blocks in the style above if it must be identical); keep the SRT's text and times if one exists.
5. Accents, music and effects.
6. `hyperframes check --json` with no errors; `hyperframes snapshot` on the opening, pivot, document, close and every section change; look at the frames before delivering. Then review at speed, then one representative frame per beat and short strips around the fastest edits. Deliver the master, captions, edit source, credits and a versioned review note.

## Review (pass/fail)

- [ ] Muted preview: the first beat identifies the topic.
- [ ] Each highlight triggers on the spoken phrase and the source stays legible.
- [ ] Section boundaries sit on phrase starts; no gap between sections.
- [ ] Face detail and letters pass at phone size; contrast of captions on light backgrounds.
- [ ] Voice track intact (hash or null test against the supplied mix).
- [ ] Caption changes, reveals and sound accents are on their cues in the exported master (extract frames at cue times).
- [ ] Credits: author, licence, link for every image; reconstructions labelled; paraphrases labelled.

## Proven versus experimental

| Item | Status |
| --- | --- |
| The structure, device list, numbers and sound bank | **Reference project delivered** (100.9 s, 15 sections). The sources do not record approval, views or a review verdict: treat each number as the calibration of that one piece. **Not verified** beyond that. |
| Generated footage for missing shots, generated 3D gallery | **Experimental**; label as reconstruction. |
| Music generated with frequency carving | Used in the reference; effect not measured in the sources. |

## Worked example (invented)

Narration: 45 s about why people say "I'll start Monday".
1. 0-0.6 s: three flash shots (a calendar close-up, a coffee cup, a clock), then black.
2. 0.7-6 s: the phrase "If you need a perfect Monday" assembles word by word on black.
3. 6-14 s: archive montage of calendars and trains, cuts every 0.5 s.
4. 14-19 s: a dictionary page enters from below; "procrastinate" highlighted on the word.
5. 19-26 s: phone with notifications, one per phrase ("Start today?", "Tomorrow, maybe").
6. 26-27 s: pivot: black, a stroke draws, the word "NOW" pops and flies out.
7. 27-45 s: light window with a progress bar, then the close on a white background with a single object and the channel name.
Accent flashes at 6, 14, 19, 26, 27; about 63 sound effects.
