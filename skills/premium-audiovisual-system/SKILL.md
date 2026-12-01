---
name: premium-audiovisual-system
description: "Define and enforce one visual and sound system for a series of short vertical videos, quizzes or carousels: a restrained palette with one accent, type scale and layout zones for 1080x1920, a rhythm rule (visual change every 2.5 s, no punch zooms), a transition family, a sound role table with levels, a real-footage-plus-headline format, animated charts for real numbers, and a QA checklist with loudness and file-size gates. Use when building reusable templates, onboarding a new episode into an existing look, or auditing why a series feels inconsistent or cheap. For planning one edit's beats use fast-paced-retention-editing; for paper-material history reels use history-sound-transitions."
---

# Premium audiovisual system

A series looks premium when its decisions repeat: the same palette, the same type scale, the same entrance, the same sound for the same event. This skill turns those decisions into a token file the whole team (and every script) reads, and gives the rules that keep a fast-paced edit from feeling like a pile of slides.

## When to use / when not

Use it when:
- you are about to design or render a series (reels, quizzes, covers, carousels) and want it consistent;
- a series looks "off" and you need to audit which rule broke;
- you are adding a new episode to a series that already has a look.

Pick a sibling instead when:
- you are planning one specific edit's beats and cuts: [fast-paced-retention-editing](../fast-paced-retention-editing/SKILL.md);
- the series is paper-and-ink history collage: [history-sound-transitions](../history-sound-transitions/SKILL.md);
- you are writing the opening: [video-hook](../video-hook/SKILL.md);
- you need a one-off cinematic look rather than a repeating system: [motion-studio-method](../motion-studio-method/SKILL.md).

## Inputs and tools

- The creator's existing materials: logo, brand colours, two or three finished videos you like, a transcript.
- [`templates/series-style-tokens.json`](../../templates/series-style-tokens.json): copy it per series; all values below are parameters.
- Any renderer that is a pure function of time (HTML plus a headless browser, HyperFrames, Remotion). See [`vendor/hyperframes`](../../vendor/hyperframes/) for captions and registry blocks.
- ffmpeg for loudness (`ebur128`), contact sheets and encoding; [`tools/pacing-report`](../../tools/pacing-report/README.md) for cadence.
- Sound: [fast-paced-retention-editing / sound design by intent](../fast-paced-retention-editing/references/sound-design-by-intent.md).

## Procedure

### 1. Define the tokens (one accent, restrained)

1. **Palette:** a dark neutral base, white text, one accent colour for what matters (figures, the active caption word, bars, CTA), and optionally a second tone used only in a gradient with the accent, never for text blocks. The topic of an episode changes the **background pattern** (space, circuit, lab, money), never the palette.
2. **Type:** one family with weights 600 to 900. Hook headline in capitals, 82 to 94 px at 1080 px width, tracking about -2 px, keyword in the accent colour, entering word by word from a mask and starting at t = -0.2 s so frame 0 already has text. Figures 150 to 230 px, tabular numerals, tracking about -6 px, accent colour, with a bar under them. Captions 70 px, weight 800, white, active word in the accent, 1 to 3 words per group, soft shadow instead of a thick outline. Source credits 22 px muted grey. No emoji on screen: convert to vector line icons.
3. **Layout (1080 x 1920):** keep all key content at least 5 percent from every edge. Beat zone at y 560 to 1000, hero object 930 to 1300 (an icon of about 330 px with a halo, rotating rings and a stroke that draws itself), captions at 1300, CTA at 1490, "next episode" chip at 1620, logo top right from the second beat, source credit bottom left, an 8 px progress bar.
4. **Atmosphere (always on):** vignette, grain at about 7.5 percent, a light sweep every 4.6 s, about 46 particles in two depths for parallax, and a watermark of the beat's key figure or word at about 420 px and 4.5 percent opacity drifting slowly.
5. Save these as your token file. Scripts and reviews read the tokens; nobody retypes hex codes.

### 2. Rhythm rules ("dynamic without slides")

- A change on screen at least every 2.5 s. Each beat cuts the background with a wipe (an inset with a luminous edge, direction alternating); if a beat lasts more than 3.2 s add an intermediate background variant.
- Slow Ken Burns on stills (scale 1.02 to 1.10, drift plus or minus 16 px). **No punch-in zoom bumps and no shakes on every beat**; they were rejected by the producer.
- Entrances: translate 34 px to 0 plus opacity with a cubic ease-out and scale 0.97 to 1.0; exits take 0.22 s.
- Frame 0 is a visible consequence (a figure or headline already on screen); the first number appears before 1.5 s; the headline is not the same sentence as the voice.
- Put the world (background, hero, watermark) on a virtual camera that does a dolly and pan per scene on one of five alternating paths, with real parallax (the background moves less than the foreground). Each beat cuts to another "place".
- Text lives in the scene: chips and titles alternate centre, left and right; numbers stay centred.
- At least 4 to 5 different places per reel: headline plus figure, side chip, source card, chart, hero image, closing question. Nothing stays more than 2.5 s without change.
- The hero icon belongs to the beat: it changes with the beat's own subject. A stale icon from the previous beat is a known bug (check on the contact sheet).

### 3. Real footage first ("clip plus headline" format)

The format that the producer approved for news-style reels: real video or photo from the source runs full screen, cutting every 2 to 4 s with a wipe and a soft Ken Burns on photos; a fixed headline band at the top (white text, accent keyword, 2 to 3 lines at about 68 px, left-aligned with an accent bar); captions at the bottom; animated charts only when there are real numbers, on a glass panel over the footage; an inset capture of the source story at the source-card beat; a small credit bottom-left that changes with each clip; a closing question plus follow and comment prompts.

- At least 70 percent of the contact-sheet frames show real material; no emoji or large icon heroes in this mode.
- Source cards: a browser-style card with the real headline, date, URL and the key quote with an accent marker that draws itself. It is the honest substitute for a screenshot you could not take. Never simulate a screenshot with invented text.
- Prohibited: third-party logos used as decoration, photos of real people without rights, invented figures.

### 4. Numbers as animated charts (real data only)

- **Bars:** horizontal bars that grow while the number counts up; highlight the one that matters in the accent colour; value and unit per item.
- **Ring:** a proportion (21 of 25, 6 of 13).
- **Timeline:** a marker that travels a line with milestones (a duration).
- Never invent a series. One data point means a counter with a bar or a ring, not a curve.
- Sound: the number beat carries riser, impact and about eight ticks; the chart inherits the ticks.
- Every number comes from a source you can name; the same value feeds the chart, the title and the caption (one variable, not baked pixels).

### 5. Transition family

Choose a small family and repeat it: a wipe with a luminous edge, a blur push, plus a flash or film burn only at block changes. Avoid fades and straight cuts as the only transitions. Forbidden by default (they make "template flavour"): particle explosions, RGB split, lens flare, neon glow, bouncy easing on everything, glassmorphism everywhere, linear motion, big centred text on a gradient with a logo at the end, generic piano-and-strings. A style may reclaim one of these only if it is a signature trait and you say so.

### 6. Sound roles

| Event | Sound | Level (relative gain) |
| --- | --- | --- |
| Frame 0 | sub hit about 1.2 s plus impact | 0.9 / 0.55 |
| Every beat | whoosh 0.2 s before | 0.5 |
| Number beat | riser 1.08 s before (if there is room), impact, 8 ticks falling 0.5 to 0.2 | 0.42 / 0.7 / 0.5 |
| Chip | click | 0.6 |
| Title | ding | 0.45 |
| Icon | click plus shimmer | 0.5 / 0.18 |
| Closing question | swell 0.8 s before, then ding | 0.5 / 0.4 |
| CTA | shimmer plus click | 0.5 / 0.6 |
| Bed | a pad progression at about 100 BPM, gain 0.17, sidechained to the voice, fade out 1.2 s | |
| Master | -14 LUFS (ebur128) with a limiter | |

Quizzes: bed at 0.6 (no voice) and a riser before each reveal. Carousels: bed plus whoosh plus click, 6 dB lower. Every SFX has a visible cause; keep whoosh under 10 percent of cues. Details, silences and ducking: [sound design by intent](../fast-paced-retention-editing/references/sound-design-by-intent.md).

### 7. Other formats in the same system

- **Quiz:** progress dots and "Question n of 3", options on glass with a letter in an accent circle, a countdown arc, the reveal in an accent pill with a check, a closing trophy and CTA.
- **Carousel (1080 x 1350):** every slide is a 4.5 s MP4 plus a still cover; black background, large left-aligned text, hero icon on top, a kicker, a figure with an accent bar, tiny logo bottom right, position dots. No 01/02/03 numbering if the producer decided against it; ask viewers to "comment which one".
- **Cover:** hide the captions, add a top shadow and a 112 px headline with the keyword in the accent.
- Never use the system's hook title past the hook (title text only in the first shot).

### 8. Prototype before the series

Make three artefacts before the batch: a title card, an evidence card (source card or chart), and a narration beat with captions. Export them, then check legibility at phone size, motion restraint and loudness against the numbers above. Record the token values you settled on.

## Review criteria (pass/fail)

1. Contact sheet of 9 frames read as an image: nothing overlapping or cut, only palette colours, frame 0 has content, the hero icon matches the beat text.
2. Duration 45 s or less for a short, loudness -14 plus or minus 0.7 LUFS, file size 7 MB or less (CRF 24, maxrate 1400k) when the platform needs it.
3. No stretch longer than 2.5 s without a visual change (run the pacing report with `--max-static 2.5`); no more than 2 zoom bumps (target 0).
4. Render console shows no missing word anchors: if a word anchor is missing, an element's end time resolves to infinity and the element stays on screen. In hand-built scenes wrap such elements in a guard that redirects to the next anchor.
5. No acronym read letter by letter by the voice; no emoji on screen; no third-party logos or invented figures.
6. A cover regenerated with the same tokens and copied into the delivery package.
7. Each sound has a visible cause; the voice is clear in an audio-only pass.

## Proven vs experimental

| Technique | Status |
| --- | --- |
| Palette discipline (one accent, topic changes the pattern not the palette); type scale and layout zones | Proven in production (producer-specified for a recurring series; delivered). |
| Wipe per beat, change at least every 2.5 s, no punch zooms | Proven in production (producer rejected punch zoom explicitly). |
| "Clip plus headline" real-footage format; at least 70 percent real material | Proven in production (approved by the producer); in a restricted network the source-card substitute was used. |
| Animated bar, ring and timeline charts for real numbers | Proven in production on about nine reels; the claim that charts raise retention is Not verified. |
| Sound role table and gains | Proven in production as a starting mix; the numbers are starting points. |
| Virtual camera with five dolly/pan paths | Proven in production for the reel engine; value against simple Ken Burns Not verified. |
| Carousels with 4.5 s animated slides | Experimental (one series). |
| Token file template and pacing gates | Experimental (written to systematize the practice). |

## Worked example (invented): a "daily science fact" series

Tokens: base `#0A0A0C`, accent `#2EC4B6` (replace the example orange with your own), type family Inter at weights 800 and 900. Episode 14 is about heat in cities.

1. Frame 0: headline "CITIES RUN 5 DEGREES HOTTER" with "5 DEGREES" in the accent over real thermal footage; sub hit plus impact.
2. 1.2 s: first figure counts up 0 to 5 with riser, impact, ticks. Wipe left to right.
3. 2.5 s: source card of the real study with the key quote, wipe right to left.
4. 5 s: bar chart of three cities (values from the study), highest bar in the accent.
5. 9 s: closing question and comment prompt; bed fades out in 1.2 s.

Review: 9-frame contact sheet, pacing report at 2.5 s, loudness -14 plus or minus 0.7, cover rendered from the same tokens.
