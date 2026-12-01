# Beat map for a retention edit

The beat map is the single planning file for picture, sound and captions. Everything downstream (cuts, caption groups, sound cues, the pacing report) reads from it. Start from [`templates/retention-beat-map.csv`](../../../templates/retention-beat-map.csv).

## Columns

| Column | What goes in it |
| --- | --- |
| `beat_id`, `t_start`, `t_end` | One row per beat. `t_start` of each row equals `t_end` of the previous one. Seconds. |
| `function` | `hook`, `context`, `proof`, `reaction`, `reveal`, `silence`, `payoff`, `cta`. A piece with no `proof` or no `payoff` row is not finished. |
| `density` | `burst` (images under 1 s, down to 1 to 4 frames), `normal` (1.2 to 2.8 s per shot), `hold` (3 s or more). |
| `viewer_learns` | One line: the single idea this beat adds. If you cannot write it, delete the beat. |
| `voice_words`, `anchor_word` | The narration in the beat and the word the cut lands on. Take the time from word timings. |
| `picture`, `shot_scale` | What is on screen, and wide / medium / close / macro / screen. |
| `cut_in_type`, `cut_cause` | How the beat is entered (hard, match, smash, cut on action, insert, cutaway, cross cut, whip, jump, J-cut, L-cut, montage) and why, in one line. A cut with no cause is surplus. |
| `visual_change` | What changes on screen that the viewer can see (new shot, scale, graphic building, counter, caption group). |
| `on_screen_text` | Title text only in the hook rows. Other rows carry captions, which are generated from the word timings. |
| `sound_bed`, `sound_cue`, `sound_cue_offset_ms`, `music_state`, `audio_offset` | See [sound design by intent](sound-design-by-intent.md). `audio_offset` records J-cuts and L-cuts. |
| `open_loop` | The question this beat opens (`Q1 open`), advances or closes. Every opened loop must be closed before the CTA. |
| `source_asset`, `review_note` | The clip and exact interval, and what to check in the review. |

## Anchoring to words

Never copy seconds by eye. Transcribe the final voice with word timings and look cut times up by word:

```python
import json
words = json.load(open("voice_words.json"))   # [[text, start_s, end_s], ...] from your ASR

def at(word, nth=1):
    hits = [w for w in words if w[0].strip(".,!?¿¡").lower() == word.lower()]
    return hits[nth - 1][1]                     # start time of the nth occurrence

print(at("anything"))   # cut here; start a caption group, or an SFX, 1 to 3 frames earlier if you want it to land with the syllable
```

Re-run it whenever the voice changes. Cut times derived from words survive a re-recorded voice; times typed in seconds do not.

## Rhythm numbers

| Piece | What the sources measured or set |
| --- | --- |
| Fully cut brickfilm explainer | Shots of 1.2 to 2.8 s following the voice line; only lip-sync shots or the punchline of a gag reach 3 to 4 s; a shot over 4 s without lips or a gag is boring. A reference trailer measured with ffmpeg: 103 shots in 158 s, median 1.1 s, mean 1.5 s, with recurring motifs and black frames between acts. |
| Vertical news/explainer reel | A visible change every 2.5 s or less; every beat cuts the background with a wipe whose direction alternates; if a beat lasts more than 3.2 s, add an intermediate background variant. At least 4 to 5 different "places" per reel (headline plus number, side chip, source card, chart, hero image, closing question). |
| Reference quote reel (analysis of one real reel) | About 3.5 images per second on average, bimodal: 8 bursts of 1 to 4 frames per image (15 to 30 images per second, about 60 images in about 4 s) alternating with 14 holds of 0.7 to 2.9 s (about 19 s) on a talking face while text moves around it. Shortest shot 1 frame. Transitions last 1 to 4 frames. About 95 to 100 images in 27.5 s. |
| Presenter plus screen reel | Shots average 1.1 to 1.4 s and none over about 2.8 s in the third-party playbook; first cut at 0.6 to 1.0 s on the first charged word; the speaker is never off screen for more than about 3.5 s. Source: [`vendor/hyperframes-student-kit/docs/EDITING-PLAYBOOK.md`](../../../vendor/hyperframes-student-kit/docs/EDITING-PLAYBOOK.md). |
| One continuous shot (code-built UI film) | No hard cuts in 47 s: change comes from camera moves, zooms into cards, a counter climbing and transformations. Detected with ffmpeg scene threshold 0.25. This is a legitimate alternative to cutting; the rule that something visible changes every 3 s still applies. |

Use these as a scale, not a target. Pick the row closest to your format, then check your own export with the pacing report.

## Burst and hold grammar

1. **Plan rhythm before images.** In the script mark which phrases are bursts and which are holds. Never two holds in a row. No hold without text or motion built around the subject.
2. **In a burst, the subject stays where it is and the picture changes** (the same object photographed from far to near; eighteen shots of one monument in 0.8 s; a dozen taxis in 0.5 s). This reads as a continuous match cut, not as five to eight unrelated pictures.
3. **Words surround the subject and accumulate:** they enter one at a time at the sides of the face or in a staircase, and leave one at a time before the cut. Clear the text a little before the cut, not at it.
4. **Everything passes through one texture family** (screen grid, scan lines, saturated tints, 1-bit, negatives, flashes), applied sparingly and only on holds and bursts, not on every shot. This is a style choice, not a requirement.
5. **Do not cover the burst with a slow camera push.** Movement comes from the footage itself, from scale jumps between shots and from the cuts.
6. Measure a reference frame by frame (30 fps) in its burst sections. A pass at one frame every 0.5 to 1 s hides 1 to 2 frame bursts, which is exactly what defines this style.

## Hook, middle and ending budget

| Moment | Rule |
| --- | --- |
| 0 to 0.5 s | something moves or contradicts on frame 1; at most 0.3 s of black or empty frame; no logo, no slow title |
| 0 to 3 s | the hook is complete: image, first spoken words and on-screen title all carry the same promise |
| 3 to 10 s | proof or first piece of value; this is where a stretch with no change shows up first |
| middle | alternate context, proof, reaction; one real silence before the turn |
| 60 to 75 % | hero moment: the clearest image, the loudest sound |
| final 0.8 to 1.2 s | a composed frame with a micro-movement; it is also the cover; if you loop, it matches frame 1 |

Open loops: plant the question in the hook, give partial answers on a schedule (a third of the way, two thirds), close it before the CTA. A random question mark or a recurring decoration is not a loop.

## Reading time and caption timing

- Text that has finished entering stays about (letters / 15 + 1.5) s. If in doubt, make it longer; do not cut before people finish reading.
- A title card lasts at least 4 s. A full-sentence subtitle lasts at least 1.8 s and at least the spoken line plus 0.6 s. Word-by-word captions follow the word timings, 1 to 3 words per group.
- Fewer words per screen when the cutting is fast.
- Keep key text out of the platform interface zones (top 130 px labels, the bottom caption area) and at least 5 % from every edge.

## Dosage limits (from the cut-by-intent repertoire)

- Match cuts: 1 to 2 per minute at most. Smash cut: one per short piece.
- Zoom bumps: avoid. Flashes and film burns: only at block changes.
- One conspicuous cut type per idea.
- Sound cuts before or after the picture on at least a third of the changes.

## Open to the first frame, close on the cover

A short that loops should end on a line or image that returns to frame 1. A short that sells a longer video can give away the end of the body (30 to 45 s) because the short advertises the long one. Neither version should explain the joke.

## Beat-map review (before you build)

- Does each row have `viewer_learns`, `cut_cause` and `visual_change`?
- Is there a row with `function = payoff` at a timestamp that matches the promise in the hook?
- Is any density sequence `hold, hold`? Is any stretch over 3 s with an empty `visual_change`?
- Do the `sound_cue` cells reference things the viewer sees? Is there at least one `silence` row before the turn?
- After export, run `pacing_report.py --beats` and compare planned and detected cuts; explain every difference over 250 ms.
