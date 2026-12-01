---
name: epic-vertical-essay
description: "Turn a short voice recording (a 15-60 s philosophical quote, reflection or classical fragment) into an epic 9:16 essay: a strong opening of real footage and famous paintings, giant uppercase words in difference blend locked to the voice, a turn on black with word-by-word text and one red word, a black-and-white return, one final word on black that loops into the first frame, with text behind the subject, epic music with a silence before the turn, and effects on the cuts. A planner drafts structure, shots, music and effects from the audio alone. Use for short grandiose reflections; for a long argued voice-over use vertical-documentary-essay; for words read verbatim in fast cuts use reading-edit-fast-cut-style."
---

# Epic vertical essay

A 15-60 s voice becomes a four-part video: **strong images -> turn on black -> black-and-white return -> one final word**, closing with a fade into the first frame so it loops. The reference piece was 19.4 s: a quote about how short life is, cut after about ten rounds of corrections from its owner. Every rule below comes from one of those corrections.

## When to use / when not

Use when the voice is short, grandiose and has a hinge ("But..."): a quote, a reflection, a classical fragment, where famous paintings and real footage should hit hard.

Pick a sibling when:
- the voice is long and argues with documents and evidence: [vertical-documentary-essay](../vertical-documentary-essay/SKILL.md);
- the text itself is the picture (readings): [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md);
- you need cut-choice theory: [intent-driven-cuts](../intent-driven-cuts/SKILL.md).

## Inputs and tools

- Voice file (mp3/wav) with per-word timestamps (any ASR). If the owner also gives the written phrase, use it only to verify the transcript.
- Real footage and public-domain paintings, never AI-generated images (see [references/sourcing.md](references/sourcing.md) and [public-domain-footage-sourcing](../public-domain-footage-sourcing/SKILL.md)).
- [HyperFrames](../../vendor/hyperframes/) for the composition (one project per video), ffmpeg ([ffmpeg-skill](../../vendor/ffmpeg-skill/)) for montage, Python with numpy, Pillow, scipy (opencv-python-headless only for painting cut-outs).
- Portable helpers in this repo: [plan_turn.py](../../tools/essay-planner/plan_turn.py) (drafts turn, black section, return, final word, cut times, big words and audio moments from word timestamps), [cutout_dark_bg.py](../../tools/essay-planner/cutout_dark_bg.py) (statue on dark ground to transparent PNG), [text-behind-subject](../../tools/text-behind-subject/) (word behind a subject).
- Plan format and the original script behaviours: [references/plan-schema.md](references/plan-schema.md).

## Structure (the one that was asked for)

1. **Strong opening with images.** Colour montage, no black at the start. The first frame is the hook, so it must hit.
2. **Turn on black at the midpoint**, on the hinge word ("But..."). About 0.4 s of total musical silence before it, then a hit.
3. **Return to images in black and white**: the intimate, the human.
4. **Close on black**: one white word ("WAS"). Optional: the author's bust or portrait beneath. At the very end fade to the first frame so the video loops.

The planner picks the turn as the first adversative word (but, yet, however, still, though, although...) between 30 % and 75 % of the speech, or the longest pause near the middle; the black section ends at the first pause of at least 0.22 s after about 2.5 s of speech; the last word goes alone on black.

## Big words (image sections)

- Copy the reference literally: one word (or two short) per cut, **no animation, hard change**.
- Montserrat Black 900, uppercase, white-to-light-grey gradient, `mix-blend-mode: difference` with no ancestor that isolates the blend.
- Position `top: 560px` (it was moved down for social safe margins). Size `min(170, 930 / (letters x 0.76))` px.
- The word appears one frame before the voice says it and stays until the next word.
- **Legibility**: with `difference`, a mid-grey background makes the letters grey. Push the text band toward dark (dark background) or light (light background) with a Gaussian band: weight `exp(-((y - 645) / 240)^2)`; measure the mean luminance of the region (x 90-990, y 560-730) with a smoothed average (`0.6*prev + 0.4*now`, reset on jumps over 0.15); if mean < 0.5 darken by `g = clip(0.22 / mean, 0.4, 1)`, else lighten by `g = clip(0.2 / (1 - mean), 0.4, 1)`. Check snapshots of words over sky and clouds: "NOT IT" over a bright sky was unreadable before the band.

## Text on black (the turn)

- Groups of 1-2 lines revealed word by word at the voice's rhythm, no animation (dry appearance).
- White 68 px; the key word in red `#ff1a4b` at 100 px (in the plan: a line ending with `*`).
- Alignment alternates centre, right, left; heights between 740 and 820 px.
- The groups end on a content word; that word goes alone and red.

## Text behind the subject

- **Complete occlusion** (subject entirely in front): what the owner asked for a rocket ("put the text behind the rocket").
- **Partial occlusion** (the subject covers only the base of the letters): rejected on a baby and a woman ("odd space", "odd, cut text"); the owner preferred the whole word in front. Use it only if it looks natural and get approval.
- Never hide a letter that changes the word: "QUE" -> "OUE" (the tail of the Q), "EL" -> "EI". Remove the occlusion or move the shot.
- Limit to the named subject (a rocket, not the tower: restrict by x range).
- Cut-out types: person (a person-segmentation model; fails on paintings and objects), object (colour that differs from the sky: rockets, towers, buildings), painting (GrabCut with a rectangle; needs OpenCV). Always QA the cut-out over a red background; if the edges are dirty (a statue in the foreground) do not use it. Use [text-behind-subject](../../tools/text-behind-subject/) for a still shot.

## Montage and motion

- Cuts of 0.4-1.0 s. Cutting every 4 frames made the owner say "dizzying".
- Transitions (ffmpeg `xfade`): `zoomin` and `hblur` for strong entrances; `fadewhite` for a flash; `smoothup` / `smoothleft` to slide; `fade` of 2-3 frames as a soft cut. Overlap 2-6 frames.
- Famous paintings with Ken Burns (`desde`, `hasta`, zoom 1.0-1.3), with a sudden push-in to a detail (skull, face) as a punch (zoom 2.0-2.25).
- Slow motion (speed 0.55-0.7) on epic footage: lift-off, stadium, celebration.
- **No added shake or vibration** (stable image preference).
- Grade: dark and dramatic for the opening; the return in black and white with contrast. Grade the video **and** each cut-out so they match. Presets: colour `contrast 0.28, exposure -0.1, saturation -0.3, blacks -0.25, highlights -0.1, vignette 0.55 (feather 0.6), grain 0.45`; b/w `contrast 0.32, exposure -0.12, saturation -1, blacks -0.3, vignette 0.6, grain 0.5`.
- Frame the 9:16 crop so the subject stays inside; remove cinema black bars automatically (`cropdetect=24:2:0`); apply `unsharp=5:5:0.9:5:5:0.0` to sources of 720p or less and say so.

## Material

- **Yes**: modern real footage in tune with the script (a moon-landing launch, a world-cup final, mountains and aerial landscapes, families), hopecore-style clips, famous public-domain paintings.
- **No**: generated images ("do not use AI photos"), hourglasses and clocks as the obvious metaphor for time, clips with burned-in subtitles, watermarks or banners ("You can download..."), 720p when HD is available.
- Credits and sources go in the video **description**, not on screen.

## Sound

- The voice rules: the voice must be at least +7 dB above the bed (RMS per 0.5 s window). Deliberate exceptions: the hit on the turn word and the final impact.
- Music: hybrid epic (taiko, brass, strings, wordless choir). A music generator does not respect second-level structure: measure its envelope (RMS every 0.25 s) and use its own hits as the entry of each section; automate volume under the voice. A prompt cannot name composers.
- Effects: low rumble under epic shots, air whoosh on blurred transitions, reversed cymbal before sudden push-ins, low hit on key words, a riser before the turn, impact + low drop at the close.
- The final impact goes **after** the last word, not on it, or it covers the word.
- Integrated loudness about -14 to -16 LUFS, true peak at or below -1 dBTP.
- Reference automation (volume points `[seconds, level]`): opening music `[0,.42] [.3,.22] ... [end-0.85,.18]`; turn `[0,.32] [.3,.24] [.5,.16] ... [len,.22]`; return `[0,.36] [.3,.22] [len-.25,.26]`, fading to 0 at the end. Effects at volume 0.12-0.5; riser at 0.12, turn impact 0.4 (1.4 s, 1 s fade), close drop 0.3, final impact 0.5.

## Procedure

1. New project per video. Copy the audio to `assets/` and get word timings.
2. If the quote has an author, find their bust on Wikimedia, choose the darkest, plainest background, cut it with `cutout_dark_bg.py` and look at the preview on red. No bust: the close is the word alone.
3. Run `plan_turn.py words.json --out structure.json` and build the plan: sections, shots from your library (tag by what is said, never repeat an image, opening in an epic tone, return in an intimate tone, last pre-turn shot and a few short ones as a push-in punch), music entries on its hits, effects.
4. Build the montages with ffmpeg (stills: Ken Burns by cropping a moving box with an ease `1 - (1-a)^2.2`, then `scale`; video: crop, slow, `fps=30`, `scale` at 2x, `zoompan`, then xfade chain), the legibility band, cut-outs, grade, text sections and the loop splice.
5. Review (below), fix the plan (change a shot's source, segment or x, remove an occlusion) and rebuild only what changed. Note: regenerating text sections rewrites hand edits made in an editor; pass edits through the plan.
6. Mix test: audio-only render, measure LUFS, peak and voice-over-bed per window.
7. Lint/check, snapshots of words over sky/clouds, the black and the close; delete scratch files. Give two sentences about what is seen plus the sources for the description.

## Review (pass/fail)

- [ ] Contact sheet of every shot: it fits what is said at that moment, is framed inside 9:16, and no image repeats.
- [ ] Cut-out QA over red: clean edges, no letter-changing occlusion.
- [ ] Words over sky or clouds readable (difference-blend band working).
- [ ] The black section reads word by word on the voice; red word only on content words.
- [ ] Voice at least +7 dB over bed except the two intended exceptions; -14 to -16 LUFS; peak <= -1 dBTP.
- [ ] The final impact does not cover the last word; the last frame fades into the first (loop).
- [ ] No burned-in subtitles, watermarks or banners in sources; no hourglass or clock for time.

## Proven versus experimental

| Item | Status |
| --- | --- |
| Four-part structure, big-word rules, black text rules, occlusion rules, material rules, sound rules | **Built from about ten rounds of the owner's corrections on one 19.4 s piece.** The sources record the corrections, not a final approval. |
| Automatic planner (turn, shots, music, effects) | **Built; used on that one piece's plan.** Its outputs are drafts ("a very complete draft, not a blind final"). Other voices **not verified**. |
| Painting cut-outs by GrabCut | **Experimental**: dirty edges on foreground statues; QA over red is mandatory. |
| xfade transitions + Ken Burns | Used in the piece. Later short-reading work moved toward hard cuts with no push-ins; choose by piece. |

## Worked example (invented)

Voice: "We chase glory ... and we are shocked how little of life was ours. But what we spend on trifles is gone forever... Was it ever ours?" 21 s.
- 0-9.7 s colour montage: 14 shots (launch footage 0.6x, a famous seascape painting with a push to a detail, crowd, mountains), one word per cut ("GLORY", "SHOCKED", "LITTLE"...).
- 9.7-14 s black: "BUT*", "WE SPEND", "ON TRIFLES*", "AND IT'S", "GONE*"; 0.4 s silence, then a hit on "BUT".
- 14-19.5 s b/w return: four shots, one with a cut-out figure and a word behind.
- 19.5-21 s "WAS" alone with the author's bust below; last frame fades into frame 1; impact after the word.
