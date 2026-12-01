---
name: stickman-deliverables
description: "Turn an approved 16:9 stick-figure episode into its release package without re-animating: 3 parts plus 2 Shorts cut at sentence silences, a vertical 9:16 version, A/B thumbnails, vertical and per-fragment covers, copy with chapters and a real-vs-invented note, and per-file QA (loudness, size, duration). Gives the cut-selection algorithm, overlay details, cover rules, pass/fail checks and a 3-day release calendar. Use after the long cut is approved; do not touch script, voice or animation. For making the episode use stickman-video; for the title wording use what-if-video-titles; for publishing mechanics use social-publishing."
---

# Stick-figure animation deliverables

Do not touch script, voice or animation. Everything comes from the same engine and the same timing. A suggestion tool **proposes** (cuts, candidate frames); the director **decides** (which two moments are Shorts, which frame and punchline go on each cover, the final texts, approval). Measured on a 5:44 episode on two cores, the whole package took 11.4 minutes of machine time with one command.

## When to use, when not

Use when a 16:9 episode is approved and you need the vertical version, the parts, the Shorts, covers, copy and QA. Do not use to change the story. If the long video is longer than about 4:30 the parts exceed 90 s: say so and offer 4 parts. Publishing is a separate approved step (`social-publishing`).

## Package

| Piece | Format | Where | Notes |
| --- | --- | --- | --- |
| Full episode | 16:9 | Video platform | The main piece |
| 2 Shorts | 9:16, 20 to 35 s | Shorts | A teaser with a hook and a "see how it ends" card; link to the long video as related video |
| 3 parts | 9:16, 60 to 90 s | Reels, TikTok, Facebook | "PART N/3" badge and a "continues in part N" card; over 1 minute for creator rewards |
| Full movie | 16:9 | Video platform | When 3 or 4 episodes exist, join them |
| Sequel | - | - | The topic that hits most gets a part 2 |

Calendar: day 1 the long video and part 1; day 2 Short 1 and part 2; day 3 Short 2 and part 3.

## Procedure

### A. Project laid out as an episode folder (engine renders with `?v=1`)

1. **Vertical render**: the engine takes an 800x1000 window of the world following each shot's attention point (`vx`) and scales it to 1080x1920; the title goes on top, large subtitles at the bottom, and below y = 1650 stays black for the app's bar. A standalone project can use a 720x804 window following the attention point at x1.5.
2. **Cuts**: `python cuts.py <episode> --keys word1,word2 [--useful-end SECONDS]`:
   - **Part 1** ends just before the "what if it did?" hook when that falls between 45 and 95 s; otherwise at the first third. It must end on a cliffhanger, unresolved.
   - Other parts end in sentence-end silences; the next part starts 1.5 to 3.5 s before the end of the previous one (an overlap that reminds where we were). Cut end = min(gap start + 0.3, gap end - 0.06); start = max(gap start + 0.04, gap end - 0.14).
   - **Shorts candidates**: windows of whole sentences of 18 to 33.2 s (35 s with the freeze), scored by keyword hits x2, minus 2 if the window starts with a conjunction ("and", "but", "that", "because") and plus 1 otherwise, plus 1 for a short last word; the top 6 non-overlapping windows are returned.
   - On two real episodes the suggested parts matched the hand-picked cuts within 0.11 s and the candidate Shorts covered the zones a person chose.
   - **You choose the 2 Shorts**: the most shareable moment, understandable alone. Then write them to the clip list and rename them by topic.
3. **Fragments**: cut the vertical render with the clip list (decode the overlay PNGs once, run two in parallel; pixel-identical to the slow recipe; the quality flag gives files about 20 percent smaller). Each fragment carries: its own progress bar (bone with an accent dot), the "PART N/3" badge, a 1.8 s final freeze with the card (0.25 s fade), a whoosh and a pop. If a fragment exceeds 29 MB, recompress (crf 23, 4 Mb/s).
   - End cards: "continues in part N" (parts 1 and 2), "What would you do? Comment it. Follow us" (part 3), "See how it ends: full video on the channel" (Shorts).
4. **Covers**: pick candidate frames with a clean render (`?noui=1`): a contact sheet of about 36 frames (`snap ... --sheet 10`). Build from a JSON spec per cover: `scene [t, cx, cy, scale, px, py]`, `split` with a grey half, a punchline, a tag.
5. **Copy**: `copy/copy.md` (see below).
6. **QA** per fragment and an overview sheet with the frame at 3 s and the last frame of each piece.

### B. Project outside an episode folder

One config drives the steps `mix, vertical, cuts, fragments, candidates, covers, qa, copy`, and each step writes timings:

```text
python outputs.py outputs.json --steps cuts,candidates     # suggestions in seconds
python outputs.py outputs.json                              # everything (about 11 min on 2 cores for 5:44)
```

Config keys: slug, title, final MP4, useful end (where the brand close starts), keywords, covers, clips. Steps reproduced in the 5:44 run: mix 1.4 s, vertical render 440 s (10,323 frames, resumable), cuts 0.0 s, fragments 222 s (3 parts and 2 Shorts in parallel), candidates 9.5 s, covers 2.7 s (2 thumbnails and 6 vertical covers), QA 7.7 s, copy base 0.0 s.

## Cover rules

- A 1 to 3 word punchline in italic serif that ends in an accent dot; the break-point date in monospace, small, at the top. Examples of the pattern: "It wasn't.", "Look at him, son.", "With pineapple.", "We already won."
- A large character (30 to 50 percent of the frame) with a strong expression and the object of the premise; dark background with glow. A single accent.
- Sizes: thumbnail A and B 1280x720 JPG (upload) plus 1920x1080 PNG; vertical cover 1080x1920; one per fragment. The cover is always attached when uploading.
- A thumbnail that must be read at 168x94 px (the size of a phone suggestion list) uses a short high-contrast word and a single scene or a split between reality (grey) and the alternative (colour). Characters and props can be drawn in SVG and the text kept as live HTML above the illustration, so it is editable.
- Do not put real faces, photographs or quoted sentences; real people are silhouettes with their number.

Checks: the mono tag does not cover faces or readable props; the end card does not collide with a large title; the vertical title does not touch the part badge zone; thumbnails stay readable at 168x94.

## Copy (`copy/copy.md`)

- **Long video**: 2 to 3 titles to A/B test (`what-if-video-titles`); description with chapters (times from the beats or a base copy file); **what is real and what is invented**; a note that it is a fictional story made with AI; tags; pinned comment.
- **Parts**: hook, "Part N/3", a question to comment, an invitation to follow.
- **Shorts**: the "shorts" tag and a "related video" link to the long video.
- 3 to 5 hashtags (the channel tags plus the topic); a cover table per piece; the 3-day calendar. A question to comment in every text; "follow" in the parts.

## QA and handoff

- Per fragment: loudness -14 plus or minus 0.6 LUFS, true peak at -1 dBTP or lower, at most 25 MB (29 MB for the light version), Shorts at most 35 s including the freeze.
- Same duration in 16:9, 9:16 and the audio within 0.05 s.
- Look at the sheet (frame at 3 s and last frame of each piece).
- Deliver `fragments/`, `covers/`, `copy/` and the evidence (`timings.json`, `qa.json`, sheets). Do not publish or schedule without approval; review what is already scheduled to avoid duplicates.

## Proven vs experimental

| Item | Status |
| --- | --- |
| One-command package (vertical, 3 parts, 2 Shorts, covers, QA, copy base) in 11.4 min on a 5:44 episode; parts with badge, bar and end card | **Proven in production** |
| Suggested cuts matching human choices (within 0.11 s) | **Proven** on two episodes |
| Platform publishing (long video, Shorts, parts on consecutive days) with the 3-day calendar | **Proven** for the first episodes; later scheduled; results not measured here |
| "Clear thumbnail" experiment: A split reality vs alternative, B single scene with bigger text; titles rephrased as "What would happen if..."; reading date set about two weeks later | **Experimental**: materials ready, not applied when written; no result. Baseline before the experiment: 1.3 to 2.4 percent click rate on the long videos (18,773 impressions on the best one), 44 to 54 percent viewed. Treat as a hypothesis |
| Retention or growth effect of 4 parts vs 3 | **Not verified** |

## Worked example (generic)

A 3:30 episode with the hook "what if it did?" at 61 s. Part 1: 0 to 61.7 s (cliffhanger); part 2: 59.6 to 144.4 s (2 s overlap); part 3: 144.5 to 205 s with the comment card. Shorts: 121.6 to 144.4 s (the funniest reaction, 22.8 s plus the 1.8 s freeze) and 78 to 108 s. Covers: A "Then / Now" split, grey and colour; B one scene. Copy: three titles; chapters from the beats; "Real: the scoreline. Invented: everything after." QA: all five fragments between -14.4 and -13.8 LUFS, peaks -1.7 to -2.0, 4 to 23 MB.
