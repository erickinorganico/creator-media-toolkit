---
name: fast-paced-retention-editing
description: "Plan, cut, sound and measure a fast, retention-oriented edit for Shorts, Reels, TikTok or a high-energy stretch of a longer video. Builds a beat map (what viewers learn, see and hear at each second), schedules a visual change about every 3 seconds, chooses each cut by intent, adds sound by cause, and checks the export with a pacing report, a muted test and loudness numbers. Use for pattern interrupts, burst-and-hold rhythm, word-by-word captions, real-footage inserts, animated number charts and 'it feels slow' reviews. For writing the opening lines use video-hook; for choosing cut types use intent-driven-cuts; for LEGO or history-channel edits use lego-dynamic-edit or history-reel-sound."
---

# Fast-paced retention editing

Retention comes from information arriving at a rate the viewer can follow, and from a promise that gets paid. Effects do not create it. Most "boring" cuts are not too slow; they have long stretches where picture and narration both stop advancing. This skill gives you a beat map to plan the rhythm, rules for cuts, captions and sound, and a measurement step so the review is not only a feeling.

## When to use / when not

Use it when you are planning, assembling or reviewing the edit of a vertical short, a reel, an explainer, a demo or a high-energy chapter of a long video, and the picture is already scripted or recorded.

Pick a sibling instead when:
- You still need the first sentence and first frame: [video-hook](../video-hook/SKILL.md).
- You are choosing what kind of cut or transition a moment needs: [intent-driven-cuts](../intent-driven-cuts/SKILL.md).
- The piece is a multi-camera LEGO or brickfilm cut with an edit decision list: [lego-dynamic-edit](../lego-dynamic-edit/SKILL.md).
- The piece is a collage reel with paper-material sounds: [history-sound-transitions](../history-sound-transitions/SKILL.md) and [history-reel-sound](../history-reel-sound/SKILL.md).
- You need one consistent type, color and sound system across a series: [premium-audiovisual-system](../premium-audiovisual-system/SKILL.md).
- You only need to remove silences or retakes from a talking head: use the pinned `cut-silences` and `cut-mistakes` skills in [`vendor/hyperframes-student-kit`](../../vendor/hyperframes-student-kit/).

## Inputs and tools

| Need | Tool | Notes |
| --- | --- | --- |
| Word timings | any ASR that returns per-word start/end (for example faster-whisper or a cloud transcription) | Cuts, captions and sound cues anchor to words, never to seconds you typed by hand. |
| Cut and silence passes | `cut-silences`, `cut-mistakes`, `short-form-edit` in [`vendor/hyperframes-student-kit`](../../vendor/hyperframes-student-kit/.agents/skills/short-form-edit/SKILL.md) | `short-form-edit/references/quality-gates.md` is a good gate list for the encoded final. |
| Visual beats over a talking head | [`hyperframes-video-beats`](../../vendor/hyperframes-student-kit/.agents/skills/hyperframes-video-beats/SKILL.md), [`vendor/hyperframes`](../../vendor/hyperframes/) (captions and registry blocks) | Search the registry before hand-writing a caption style or a chart. |
| Sound pass with a licensed library | [`sound-effects`](../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md) in `vendor/barty-motion-graphics` (CC0 library, `scripts/sound_pass.py`, beat-grid check, loudness proof) | Prefer recorded sounds; see [sound design by intent](references/sound-design-by-intent.md). |
| Music on the beat | [`vendor/mort1d-motion-graphics`](../../vendor/mort1d-motion-graphics/skills/motion-graphics/SKILL.md) | Composes the score on the same beat grid as the picture (cuts on downbeats, drop on the best shot). |
| Frame-synced sound effects | [`vendor/earshot`](../../vendor/earshot/) (`earshot sfx`, `earshot kit`) | Generates and auditions SFX aimed at a move (`--dur`, `--apex`). |
| Reference analysis | [`vendor/hypit`](../../vendor/hypit/) (`hypit media boundaries`, `hypit tile`) or ffmpeg | Use frame-by-frame passes for burst sections; a frame per second hides 1 to 2 frame cuts. |
| Measurement | [`tools/pacing-report`](../../tools/pacing-report/README.md), ffmpeg (`ebur128`, `blackdetect`, `loudnorm`) | Run on the exported file, not on the project. |
| Beat map | [`templates/retention-beat-map.csv`](../../templates/retention-beat-map.csv) | One row per beat; see [beat-map reference](references/beat-map.md). |

## House rules (read these first)

These came from repeated viewer and producer feedback. Treat them as defaults; override one only on purpose and write down why.

| Rule | Number or limit |
| --- | --- |
| A visible change at least every | about 3 s (target 2 to 2.5 s for talking and explainer pieces; 1.2 to 2.8 s for fully cut pieces) |
| First movement on screen | within 0.5 s; never more than 0.3 s of black or empty frame |
| Whole hook delivered | by 2 to 3 s |
| Title text on screen | only during the hook. Let it leave when the first shot ends, then use captions |
| Punch-in zoom bumps | avoid. One planned emphasis is fine; a bump on every beat is the fastest "template" tell. Use a change of scale, angle or subject instead |
| Captions | word by word (1 to 3 words per group), over the seam or clear of faces and mouths, one look for the whole piece |
| Pictures | real footage, screen recordings and source material over slides and generated stills |
| Numbers | an animated growing bar, ring or timeline built from a verified value, never a static number on a slide |
| Master loudness | -14 LUFS integrated (plus or minus 1), true peak at or below -1 dBTP, measured on the exported file |
| Flashes | no strobing; flash and burn effects only at block changes |

## Procedure

### 1. Write the promise and the payoff

1. One sentence: what the viewer will have after watching. One timestamp where it is paid (see the payoff map in [video-hook](../video-hook/SKILL.md)).
2. Decide the density: how many ideas per minute the audience can take. A cut-heavy piece needs fewer words per idea, not more graphics.

### 2. Build the beat map

Copy [`templates/retention-beat-map.csv`](../../templates/retention-beat-map.csv). One row per beat, with:
- the time range, and the function (hook, context, proof, reaction, reveal, silence, payoff, cta);
- what the viewer learns, sees and hears, in one line each;
- the word the cut lands on (`anchor_word`), taken from the word timings;
- the density: **burst** (1 to 4 frames or under 1 s per image), **normal** (1.2 to 2.8 s), **hold** (3 s or more, only for text that must be read, evidence, a reveal or a face that is talking);
- the cause of the cut and its type, the on-screen text, the sound cues and the open loop it advances.

Rules for the map (details and numbers in [beat-map.md](references/beat-map.md)):
1. Remove filler from the dialogue before adding any effect.
2. Alternate densities. Never two holds in a row. A hold needs something moving inside it (text assembling, a counter, a cursor) or a talking face.
3. Every narration line gets an image that shows it literally or with a visual joke. Abstract shots that need a caption to be understood do not count.
4. One loud idea per beat: one strong treatment (a graphic, a zoom to proof, an impact), not three.
5. A hold that carries new terms, a number or a reveal stays long enough to read: on-screen text stays about (letters / 15 + 1.5) s after it finishes entering.
6. Put the hero moment at 60 to 75 percent of the duration and the loudest sound there. End on a composed frame, held 0.8 to 1.2 s with a small movement, that works as a cover.

### 3. Choose each cut by intent

For every change of shot write what should happen in the viewer's head (compare, be surprised, anticipate, read a detail, feel time pass). Then take the cut that serves it, and write it in `cut_in_type`. Short list; the full repertoire is in [intent-driven-cuts](../intent-driven-cuts/SKILL.md).

| Viewer should... | Cut |
| --- | --- |
| see two things as one idea | graphic or conceptual match cut |
| read a detail | insert, 0.6 to 1.5 s on the named object |
| laugh or flinch | smash cut with a hard change of sound |
| feel speed | whip pan, or a burst of 1 to 4 frame images around a fixed subject |
| not notice the cut | cut on action |
| hear what comes next | J-cut: next audio enters 0.3 to 1 s early |
| keep listening while seeing something else | L-cut |

Limits: the cut lands on a word (the key word or the start of the phrase). One conspicuous cut type per idea; two match cuts in a row cancel out. Match cuts: at most 1 to 2 per minute. Smash cut: one per short piece. Sound should cut before or after the picture on at least a third of the changes, otherwise it feels like slides.

### 4. Plan the visual-change schedule

Walk down the beat map and list what changes on screen at each 2 to 3 s mark: shot, scale, angle, background, subject, a graphic building, a counter moving, a caption group changing. If a stretch has none, add one of these, in this order of preference:
1. A cut to real footage or a screen recording of the thing being said.
2. A change of scale on the same subject (wide to close), as a cut, not a bump.
3. A graphic that builds: a bar, ring or timeline growing from a verified number.
4. A shift of the background or camera plane (parallax, a wipe with direction alternating).
5. A new text group. Text alone is the weakest change; use it last.

A real change beats decoration. If a shot only demonstrates the renderer, cut it.

### 5. Build the pictures

- Prefer moving real footage; inspect source clips before locking the idea, and use exact intervals (start/end) with a visible action and consequence. Do not reuse the same scene twice (not even recropped).
- A screen recording is cropped to the phrase being spoken and zoomed so it fills its panel; a whole web page shrunk to phone size is unreadable. Small UI floating in empty space is the quickest "AI edit" tell.
- Numbers: one verified value feeds the chart, the title and the caption. Bars grow as the number counts up; a ring for a proportion; a timeline marker for a duration. With a single data point use a counter with a bar or ring, not an invented curve.
- Sources: if a claim comes from an article, a source card with the real headline, date and quote is an honest substitute for a screenshot you cannot take. Never fake a screenshot.
- Layout per format: build 9:16, 16:9 and 1:1 separately; do not crop one into another.

### 6. Captions

- Word by word, 1 to 3 words per group, active word highlighted, same box or style for the whole piece (a dark box with a thin light edge reads on dark and light footage alike).
- Never over the mouth or chin, especially in the first second; never white on a bright background (measure the pixels behind the caption).
- Captions that cross a cut move to the new shot's safe spot on the cut frame.
- Each caption group lasts at least the spoken line plus about 0.6 s, and at least 1.8 s for a full-sentence card.
- Title text appears only in the hook. If it should sit behind the speaker, mask the subject; remove it when the first shot ends.
- Numbers are digits in captions; for TTS write them out as words.

### 7. Sound by cause

Do the sound pass after the picture is locked, from the beat map. The full table, gains, offsets and recipes are in [sound-design-by-intent.md](references/sound-design-by-intent.md). In short:
- Every visible action gets a sound from the right material; a whoosh is for something that moves fast in frame, not for every cut (keep whoosh under 10 percent of cues).
- Three layers: ambience, foley, music. Voice leads: music ducks 8 to 12 dB under speech, SFX stay at least 9 dB under the voice.
- At least two real silences before the turn or the peak. The first sound after a silence is one of the most important in the piece.
- Use sound as the transition (J-cut or L-cut) at least twice.
- Place each SFX by its measured peak, not by the start of the file; hits land on onsets (goal: 0 ms offset), whoosh starts 2 frames early, a riser ends on the hit.
- Master -14 LUFS integrated, true peak at or below -1 dBTP, on the export.

### 8. Review in passes

1. **Story pass:** read the transcript against the picture. Mark the seconds where both stop advancing.
2. **Muted pass:** watch with sound off. The premise and the visual payoff must be clear.
3. **Audio-only pass:** key syllables are clear, music never masks a word, silences exist.
4. **Phone pass:** at phone size, captions, numbers and the proof are readable.
5. **Measure:** run the pacing report on the export:

```sh
python tools/pacing-report/pacing_report.py final.mp4 --max-static 3 --beats retention-beat-map.csv --json pacing.json
ffmpeg -nostats -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
ffmpeg -i final.mp4 -vf "blackdetect=d=0.1:pix_th=0.1" -an -f null - 2>&1 | grep black_start
ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=6x5" -frames:v 1 contact.png
```

6. **Frame strips:** extract 10 frames on each side of every conspicuous cut and each fast transition; they catch one-frame empty panels and captions flashing over the wrong shot.

Fix the first failure, re-export, re-measure. Do not tell anyone it "works" because the encoder exited with code 0.

## Review criteria (pass/fail)

| Check | Pass |
| --- | --- |
| Hook | a meaningful image on the first frame, first movement at or before 0.5 s, specific reason to stay by 3 s |
| Visual change | no stretch longer than 3 s without a change (pacing report STATIC list is empty, or each item has a written reason) |
| Cause | every conspicuous cut has a written intent and lands on a word |
| Bumps | no more than 2 punch-in zoom bumps in the whole piece |
| Holds | no two holds in a row; each hold has movement or a talking face |
| Image-voice match | at each cut, what you see is what is being said at that instant |
| Captions | word by word, never over faces, legible at phone size, same look throughout |
| Title text | gone after the hook |
| Sound | each visible action has a sound; under 10 percent whoosh; at least 2 true silences; at least 2 J or L cuts |
| Voice | no SFX or music within 9 dB of the voice during speech; every syllable clear in an audio-only pass |
| Loudness | -14 LUFS (plus or minus 1), true peak at or below -1 dBTP, no black frames |
| Ending | held composed frame 0.8 to 1.2 s; works as a cover; loops to the first frame if you plan a loop |

## Proven vs experimental

| Technique | Status |
| --- | --- |
| Visual change about every 3 s, no stretch over 3 s; shorter shots (1.2 to 2.8 s) for fully cut pieces | Proven in production (house rule from repeated viewer and producer feedback). Not tied to measured audience retention in the sources. |
| Title text only in the hook | Proven in production as a fixed house rule (stated twice by the producer, then applied to six drafts delivered for approval; final approval not recorded). |
| No repeated punch-in zoom bumps | Proven in production (producer rejection of bumps on every beat; replaced by wipes and slow drift of 1.02 to 1.10). |
| Word-by-word captions in 1 to 3 word groups; real footage over slides; growing-bar charts for numbers | Proven in production (house rules). |
| -14 LUFS master with limiter; ducking 8 to 12 dB under voice | Proven in production (every delivery). |
| Shot length of 1.2 to 2.8 s, narration lines each illustrated | Producer-validated direction: two earlier cuts with 4 to 10 s shots were rejected as boring and the next cut was built to these rules; approval of that cut is not recorded. Treat as Experimental. |
| Burst grammar (1 to 4 frame images around a fixed subject, alternating with 0.7 to 2.9 s holds) | Experimental: measured on one reference reel; a first attempt to copy it was judged too timid and respecified. |
| Beat-map CSV and `pacing-report` | Experimental: written to systematize the process; thresholds checked on synthetic videos only. |
| Procedural SFX recipes (numpy) | Proven for mixes shipped in several series, but recorded CC0 sounds are the safer default and the library's rule is "do not synthesize". Choose per project. |
| Retention gains from any of the above | Not verified. The sources contain no retention curves; do not promise results. |

## Worked example (invented): 30 s tutorial, "stop your router dropping calls"

Promise: the viewer learns the one placement that fixes dropouts. Payoff at 21 s; hero moment at 70 percent. Every row is 3.5 s or shorter, so no row needs a justification for a long hold. The same structure for a different topic is in [`templates/retention-beat-map.csv`](../../templates/retention-beat-map.csv).

| Time | Density | Beat | Picture and cut | Sound |
| --- | --- | --- | --- | --- |
| 0.0 to 1.8 | burst | Hook | Call frozen, then clear, in one matched frame; title text on frame 1 | Voice from frame 1; tick on the cut; no music |
| 1.8 to 4.0 | burst | Hook | Hand points at the router, insert on the word "anything"; title leaves | Soft click on the point; pad in at -26 dB |
| 4.0 to 6.5 | normal | Context | Wide shot of the room, router behind a TV | Room tone only |
| 6.5 to 9.0 | normal | Context | Signal graphic grows from verified numbers (bars) | Soft swell under the draw, no whoosh |
| 9.0 to 12.0 | hold | Proof | Cut on the action of lifting the router; contact on the shelf | Contact sound on the frame it touches |
| 12.0 to 14.5 | normal | Proof | Insert: the antenna turns | Real hinge sound; L-cut, the voice continues |
| 14.5 to 17.0 | normal | Proof | First speed-test screen, big number counting | Riser ends on an impact when the number lands |
| 17.0 to 20.0 | burst | Reaction | Three more speed-test screens, 1 s each | Tick per screen; music ducked 10 dB |
| 20.0 to 21.0 | hold | Silence | Return to the first framing, nothing moves | About 1 s of true silence |
| 21.0 to 23.5 | normal | Payoff | Split before/after, same exposure, wipe reveals the clean half | Low thud as the wipe lands; pad back at -22 dB |
| 23.5 to 26.5 | hold | Payoff | Hold on the split; caption groups change twice | None; room tone |
| 26.5 to 30.0 | normal | CTA | Composed hero frame, last second held with a micro-movement | Soft ding; pad out over 1.2 s |

Run the pacing report on the export: it should list no STATIC stretch above 3 s, at most two bumps, and every planned cut within 250 ms of a detected cut.

## More detail

- [Beat map: columns, rhythm numbers, hook and ending budgets](references/beat-map.md)
- [Sound design by intent: cue table, gains, offsets, silence, mix, recipes](references/sound-design-by-intent.md)
- [Hook writing](../video-hook/SKILL.md), [cut intent](../intent-driven-cuts/SKILL.md), [series system](../premium-audiovisual-system/SKILL.md), worked edit in [examples/retention-edit.md](../../examples/retention-edit.md)
