---
name: lego-cinematic-finishing
description: "Finish an already-rendered brick-animation edit: text placed behind the subject with masks, heavy-sans kickers and tag plates, 3-word burned subtitles, brick-wall and flash transitions, original music and intent-based sound effects mixed under the voice, and a QA pass. Includes runnable tools for text-behind placement and subtitles. Use after the cut is locked; for the cut itself use lego-dynamic-edit."
---

# Cinematic finishing for brick animation

The picture is cut and clean. This layer adds comprehension (graphics that explain the idea), legibility (subtitles), rhythm (transitions) and sound. It must never fight the voice or cover a 3D shot that already explains the idea.

## When to use / when not

- Use after [lego-dynamic-edit](../lego-dynamic-edit/SKILL.md) has produced a clean cut with voice only.
- Not for camera or light problems (fix in 3D: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md), [lego-cinematic-look](../lego-cinematic-look/SKILL.md)). Not for the render queue ([lego-renderfarm-production](../lego-renderfarm-production/SKILL.md)).
- Skip the whole layer if the brief says "clean picture". Text on screen is a request, not a default.

## Inputs and tools

- Clean cut (mp4), voice with word timings, a master timeline listing every shot and its source frames, subject masks for the shots that get text behind.
- [text_behind.py](../../tools/brickfilm-kit/text_behind.py): chooses size and position so that 6-14 % of the letters are covered by the subject, then composites.
- [subtitles_3word.py](../../tools/brickfilm-kit/subtitles_3word.py): 3-word ASS subtitles with a highlighted active word.
- [mix_cues.py](../../tools/brickfilm-kit/mix_cues.py), [duck_guard.py](../../tools/brickfilm-kit/duck_guard.py), [post_twos.py](../../tools/brickfilm-kit/post_twos.py), [contact_sheet.py](../../tools/brickfilm-kit/contact_sheet.py).
- An OFL heavy sans font (Montserrat Black was used; any 900 weight works) and ffmpeg.

## Procedure

1. **Masks of the subject** for each shot that will carry text behind it. Render the same frames as the beauty pass with only the character and what it holds visible: emission white, world black, Standard view transform, 6-16 samples, no denoise, bounces 0. Hide everything else (`hide_render`) instead of holdout of the whole city (holdout ran out of memory). About 0.4 s per frame at 16 spp on a GPU; about 3 s per frame on a CPU at 50 % size. Verify file hashes before dispatching, and render the same frame numbers as the beauty pass.
2. **Write the events from the voice times**, not from the shots: `kicker` (word or figure), `tag` (plate with a sentence), `badge` (figure plus code), `label`, `equation`, `stamp`, `brick wall`, `flash`. Every event must explain the idea: equations on plates (500 + 4,000 = 4,500), a definition beside the face, a list that acts the joke (three fall, one stays).
3. **Place text behind the subject** with `text_behind.py`. For a kicker spanning several frames pass the masks at start, middle and end with `--extra-masks`. Targets: at most 14 % of the letters covered, at least about 6-8 % so that the "behind" is noticeable, centred near the head. In a close-up where the head fills the middle, put the word on two lines to one side. QA: at least 74 % of the letters visible in every event.
4. **Burn the subtitles** with `subtitles_3word.py` (3 words per group, break on sentence punctuation and on pauses of 0.35 s or more, active word yellow at 107 %). Hide them with `--hide` while a kicker-behind or a brick wall owns the screen, and lift the lower-third tag when a subtitle is up.
5. **Transitions:** a brick wall (6x10 pieces with studs, fixed seed) only at block changes: falls in 0.36 s, leaves in 0.5 s. A soft flash (opacity 0.16) at the other cuts. No dust or particles: they read as the wrong material.
6. **Grade lightly:** `eq=contrast=1.04:saturation=1.03,noise=alls=3:allf=t` and a radial vignette. The light is already in the render.
7. **Music:** one generation, never regenerated automatically. Ask for a toy-instrument arc by seconds (pizzicato, marimba, glockenspiel, upright bass, brushes), a hole at 1-4 kHz for the voice, no vocals, no cymbal crashes, instrumental only. Check where the audio really ends (a 236 s request ended near 209.5 s) and re-sequence by sections with 0.5 s crossfades.
8. **Mix** (see [references/mix-recipe.md](references/mix-recipe.md)): voice untouched; music 12 LU under the voice with a -4 dB cut at 2.5 kHz and -8 dB ducking while the voice speaks; effects by intent from the event list; master in two passes to -14 LUFS, true peak -2 dBTP or lower.
9. **Review** with the checklist below, on a sheet at one frame every 2 s, and on frames at the start and middle of each text-behind event.

## Graphics grammar

- Font: heavy sans (weight 900). No white cards, no paper panels, no 2D props floating over 3D scenes: if something needs to be seen, build it in 3D or play a library clip.
- **Kicker:** 190 px, auto-fit to 1780 px, letters enter with `back.out(2.1)` staggered 22 ms, slow drift to 1.035. No zoom punches. A red animated strike-through corrects an idea ("1 USD for 1 USD" struck, "EXCHANGE RATE" in).
- **Tag:** solid dark block (rgba 12,12,14,0.9) with a 10 px yellow bar on the left, entering with a 0.34 s clip-path wipe; its top may not go below 800 px of 1080 or it collides with subtitles.
- **Badge:** figure plus currency code, scale 1.8 when the shot is empty (top views); never small in a corner over an empty frame.
- **Layers (higher on top):** clip 10-29, picture or rectangle 30-34, text behind 40, the cut-out subject 50, other graphics 60-79, subtitles 90, vignette 92, flash 96, bricks 97.
- A still photo layer covers any 3D clip of the same shot: give it an end time at the instant the clip starts, with its background and caption, or an animation disappears.
- Labels that name 3D objects sit at the foot of each object; the kicker sits above. Palette used: yellow #FFD21E, red #E3000B, green #00A651, blue #1E6FE0.

## Sound rules (short)

- No effect without something visible landing on that frame. No whoosh per text. No laugh tracks or generic cash-register ticks.
- Effects by intent: wall of bricks = whoosh + 12 clicks cascaded + thud + bounces; flash = soft low swoosh; kicker = soft low hit + synthetic sub falling 62 to 38 Hz; tag/badge = minimal pop; label = minimal click; pivot = riser ending exactly on the word + one impact.
- Everything else at least 9 dB under the voice; check with `duck_guard.py`. Silence before a punch line is a sound.

## Review criteria

- No text over a face; no overlapping plates; no small figures over an empty shot; no photo or rectangle hiding a 3D clip; every animation visible.
- Kicker-behind frames read in full at their start and middle.
- One brick-wall transition and one flash checked on frames in the middle of the transition.
- Highlights on plastic still have shape after the grade (not clipped), edges clean, captions readable on the brightest shot.
- ffprobe duration, frame rate and audio present in every delivered copy (including the 720p preview); decode the whole file once; measure loudness. A file that is still being written shows `moov atom not found`: wait.
- If a version is wrong, leave a `DO-NOT-USE` text file in its folder and rebuild in a new folder.

## Proven vs experimental

- **Proven:** 3-word subtitles with the active word; text-behind placement with the legibility thresholds above; the intent-based sound list and the 9 dB guard; brick-wall transitions only at block changes; no particles.
- **Experimental here:** the two tools were tested on one synthetic mask (a colour-threshold mask of a courier frame) and a generated word list, not on a full production; the placement search is a simple grid, so give it generous `--sizes`. Font weight and the ASS outline look different with different libass builds.

## Worked example

```
python tools/brickfilm-kit/text_behind.py review/0129.png mask.png "WAITING" out.png \
    --font /path/to/Heavy.otf --max-hidden 0.3
{"font_px": 53, "center": [224, 55], "hidden_share": 0.068, "output": "out.png"}

python tools/brickfilm-kit/subtitles_3word.py words.json subs.ass --width 1920 --height 1080 --uppercase
ffmpeg -i cut.mp4 -vf "ass=subs.ass" -c:a copy cut_subs.mp4
```
The first command put the word near the head of the courier, with the head covering about 7 % of the letters. The second turned 14 timed words into 14 events (each word of each 3-word group highlighted in turn). More recipes in [references/mix-recipe.md](references/mix-recipe.md) and [references/graphics-and-composition.md](references/graphics-and-composition.md).
