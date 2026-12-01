---
name: cinema-collage-style
description: "Produce a 60-70 s vertical video in a velvet, film-textured 'cinema collage' style: classical paintings and archive video as 2.5D layers with a giant word behind the subject, words framing a card, ordered strips, list cards, literal match cuts, one accent-colour keyword, and film layers (halation, light leaks, dust, grain, gate weave). Use for essays, reflections and readings that should feel calm, cultured and cinematic. For fast cuts and dark damage use reading-edit-fast-cut-style; for a documentary voice-over with documents use vertical-documentary-essay."
---

# Cinema collage style

A calm, cultured look for a spoken idea: public-domain paintings and archive clips become layers; a keyword sits behind the subject; cards, strips and word frames change every 1-3 seconds; a single colour treatment and film layers hold it together. It came from reverse-engineering a collage reel (talking bust + paintings + velvet list scenes) and four more references, then three rounds of owner feedback on one 60-70 s piece.

## When to use / when not

Use when the voice carries an argument in 14-18 sentences and you want the picture to feel like a film essay: slower than a fast-cut reading, richer than subtitles on a painting.

Use a sibling when:
- you want bursts, damage and heavy sound: [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md) (the style the same team moved to after this one);
- the narrator argues from documents, maps and archive montage: [vertical-documentary-essay](../vertical-documentary-essay/SKILL.md);
- you want one aligned burst only: [literal-match-cut](../literal-match-cut/SKILL.md);
- you want a 3 s title hook: [painting-edit-opener](../painting-edit-opener/SKILL.md).

## Inputs and tools

- Script of 14-18 sentences, each assigned a scene type and a keyword (1-2 words). If you adapt another creator's idea, write the script in your own words and say so in the caption.
- Voice: a guide voice per sentence first (any local TTS), then word timings with ASR (faster-whisper); swap in the final voice by replacing the audio and recomputing word timings.
- Pictures: The Met Open Access (CC0) and Wikimedia Commons (public domain, authors dead 100+ years); video from a free-licence stock site (shot 16:9, it works better in strips and cards than full screen). No commercial film clips. See [public-domain-footage-sourcing](../public-domain-footage-sourcing/SKILL.md) and [real-footage-sourcing](../real-footage-sourcing/SKILL.md).
- Compositor: any frame-by-frame renderer. The original used Python + Pillow to ffmpeg, one function per sentence, about 0.25 s per frame, three worker processes (about 4 minutes for 70 s). Segmentation for 2.5D: `rembg` (u2net) run on a rectangle around the subject, keeping the largest component; a luminance mask for seascapes and dark masses. Use [text-behind-subject](../../tools/text-behind-subject/) for the layer stack.
- [match_cut_align.py](../../tools/match-cut-align/match_cut_align.py) for match cuts.
- [video-damage-and-print-textures](../video-damage-and-print-textures/SKILL.md) for film dust, scratches and grain recipes (here used softly).

## The system (what makes it coherent)

| Layer | Spec |
| --- | --- |
| Format | 1080x1920, 24 fps, 60-70 s, -14 LUFS (the batch of later pieces was 30 fps) |
| Palette | wine-red velvet, ink black `#0A0808`, cream `#F3ECDE` for text, a single accent (crimson `#DA162C` in the original; use your own) only for the keyword |
| Type | one family. Light Italic for the phrase, Bold / Bold Italic for emphasis, Black condensed (75-80 % width) for the keyword, ExtraLight for numerals, small caps for the author name |
| Colour | one grade for paintings and video: lower saturation, lifted warm blacks |
| Film layers on every frame | highlight halation, a drifting light leak, film burn only on block changes (7 cuts in 70 s), soft vignette, dust and scratches, grain, +-1 px gate jitter |
| Cards | soft shadow and a 2 px cream rule; they enter with a short settle (no zoom bumps) |

## Scene types (alternate, never two equal in a row)

1. **2.5D with the word behind the subject.** Full-bleed painting; subject cut out with rembg and pasted over the text at 5-6 % more scale than the background (parallax).
2. **Words as a frame.** A card in the centre and the text on its four sides: top, side rotated -90, bottom right-aligned, side rotated +90 in the accent colour; word by word with the voice. The bottom text stays upright.
3. **Ordered collage.** 3 or 5 horizontal strips (video and painting mixed) enter one after another on black; they darken when the keyword arrives.
4. **Velvet with a list.** Large italic title and rows 01-02-03 with a card and a label, alternating sides.
5. **Match cut.** See [literal-match-cut](../literal-match-cut/SKILL.md). One at the start is a strong hook. Max two per piece.
6. **Two bands.** Painting above, video below, one keyword in each.
7. **Stacked words** on a darkened card.
8. **Close.** Darkened video strips + the call to action + the channel signature.

Three **modes** in the reference reel are worth recognising: full shot (film clip or painting, grain and motion blur, words spread wide across the frame at the exact vertical centre and appearing one by one with the voice; a keyword on a second line letter by letter, spaced), talking head (about 60 % of the time; subtitles 2-4 words, thin, centred at 48 % height), and velvet (bold subtitle at 27 % height for lists and theses). Cards in the reference appeared by hard cut with no animation, stacked diagonally up to three, and were cleared on each new idea: a cheap micro-change that restarts attention without moving the camera. If you have no person to film, use a still painting of a person from behind with a slow push and two framings as the "talking head" slot.

## Text rules

- All on-screen text is spoken words and enters with its per-word timing.
- One keyword per idea, 1-2 words, uppercase. With 8 letters or more do not exceed about 230 px.
- A word behind the subject: the subject hides one or two letters, not half the word. If the subject is wide, shrink the word or bring it in front. Check each hidden word (a covered "IM" made IMPOSSIBLE read "possible"; a covered "ES" lost the O of a word; one word lost three letters: those were left complete in front).
- Cream on a light ground (mist, sky) is unreadable: use ink `#1C1618` with no shadow. On light zones use an automatic soft dark backing for light italic.
- Text on an arc: rotate every letter by -(angle + 90 degrees). Spread condensed keywords with at least 60 px between words.

## Procedure

1. **Script and map.** 14-18 sentences, one scene type and keyword each. Write the script around one repeated metaphor (it is what viewers share). Put the premise in the first sentence as a complete, arguable idea.
2. **Guide voice and timings.** TTS per sentence, ASR per word, `timing.json`.
3. **One function per sentence** (`s1 ... sN`) using helpers: `depth` (background, text, cut-out), `card`, `strips`, `kw` (keyword), `words`, `spread`, `tile(rot=...)`, `arc_text`, `aligned`, `film`.
4. **Contact sheet of each scene before rendering**; fix legibility and framing.
5. **Audio**: voice + slow synthesised piano (60 bpm, Am-F-C-G) ducked under the voice + whooshes on full-frame cuts + a tick per card + a low hit per keyword + a shutter on match-cut images + a projector sound on clock scenes (all synthesised in the original; recorded effects sound better, see [reading-edit-fast-cut-style voice-and-sound](../reading-edit-fast-cut-style/references/voice-and-sound.md)).
6. **Render** in three processes (about 0.25 s per frame), CRF 22-24 with `-maxrate 5500k`-`7M` (grain inflates the file); `alimiter` raises the level by default: measure LUFS after it.
7. **Dense sheet of the final MP4 and strips of each match cut** before delivery.

## Review (pass/fail)

- [ ] Strip of every match-cut frame: each image is literally what the voice says; the motif stays within about 10 px.
- [ ] No card, museum label, watermark or measuring ruler visible in a match-cut image.
- [ ] Every word behind a subject still reads as that word.
- [ ] Two consecutive scenes never share a type; accent colour appears only on keywords and the close.
- [ ] -14 LUFS (+-1), peak below -1 dBTP, no black stretch.
- [ ] Credits file with a link per image.
- [ ] State what was not checked: it was never watched at speed or heard.

## Proven versus experimental

| Item | Status |
| --- | --- |
| The system and scene types (v2 to v4 of one piece) | **Built and reviewed with the owner's feedback**; never formally approved or published. The owner liked v1 ("I like it"), asked for the v2 additions, and later corrected the topic (no AI subject) and the match cuts. |
| Literal match cut correction (v4) | **Proven as a rule** from a real failure: a "time passes" cut with 14 round museum objects of which 3 were clocks, and "NOBODY" over a row of faces, were marked wrong. |
| 10 readings batch + 5 + 5 pieces in this look | **Drafts**, text verbatim, one signature element per theme (a sun that rises behind the text, bars that fall, a tied bow that loosens, a split screen of two dystopias, a lab notebook with pencil ticks). Machine-checked, none watched or heard. |
| Visual comparison to later fast-cut style | The team moved to [reading-edit-fast-cut-style](../reading-edit-fast-cut-style/SKILL.md) after feedback on a later version, so treat this look as the calmer alternative, not the current default. |

## Worked example (invented)

Script: "If the only certain thing is the end, then life is a waiting room." 16 sentences, 66 s, 24 fps.
1. Hook: match cut of 16 old portraits ending on a skull on the words "you will die", 3 frames each.
2. 2.5D: a painting of a thinking figure, WAITING behind the figure, cut-out 5 % larger.
3. Velvet list of three excuses, cards alternating sides, 01-02-03.
4. Words as a frame around a door.
5. Second match cut (11 clocks, only clocks) ending paused on "paused": accent colour on the keyword.
6. Close: darkened strips, "comment and follow", channel signature.
