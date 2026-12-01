# Reference analysis behind the style

Method used on the reference reel (1080x1920, 24 fps, 69.7 s, VP9, -14.3 LUFS integrated, loudness range 3.1): download, `ffprobe`, scene-change detection at threshold 0.3, EBU R128, ASR, then 70 frames (one per second) viewed one by one plus 12-frame strips around three transitions. Limits: caption/likes not measured; audio not heard; one reel, so a signal and not a law.

## Measurements
- Voice about 205 words, ~178 words/min, no long pauses. 18 detected cuts, really about 14 shots and ~25 card appearances: **something changes on screen every 1-3 s**.
- Call to action: comment a keyword and receive the long video by private message (needs manual or automated fulfilment).

## Shot modes
| Mode | What | Text | Use |
| --- | --- | --- | --- |
| A, full shot | film clip or painting full screen, grain, motion blur | words spread across the width (x 12 % to 88 %), exact vertical centre, appear one by one with the voice; a keyword on a second line, letter-spaced | hook (0-5 s) and three breathers (12-15, 19-23 s) |
| B, talking head | seated person, grey wall, medium shot; jumps between wide and tight per sentence | thin subtitle centred at 48 % height, 2-4 words per block | about 60 % of the time |
| C, velvet | wine-red fabric texture | bold subtitle at 27 % height | lists and theses |

Cards (in B and C): classical paintings and surreal illustrations, no frame, no shadow, square corners, **hard cut in** (0 animation frames), stacked diagonally up to 3, cleared on each new idea; one large centred card for theses.
Card positions on 1080x1920 (x, y, width): in B (130, 983, 308), (374, 1335, 330), (632, 1113, 318); in C (56, 633, 510), (350, 1075, 380), (657, 847, 380); single card in C (177, 598, 726), in B (315, 1064, 455).

Hook frame by frame: 0-0.5 s duotone flashes (cyan/black, red/grey) of one image, then a dark painting of a thoughtful figure with a skull, 5 small cut-outs jump onto it previewing the next scene, then a **3-frame white flash**, then the full painting. All within 4 s.

## Script structure worth keeping
1. Premise as a syllogism (0-5 s): "If X is the only certain thing, then we are in Y from birth."
2. Twist (5-8 s): "the odd thing is that we invent other waits."
3. List of three with a card each (8-12 s).
4. A named metaphor (15-19 s) repeated about four times: the waiting room inside the waiting room.
5. Quoted inner voice (23-25 s).
6. First-person confession (26-37 s), only if the speaker really has that experience.
7. Paradox twice (37-50 s): confidence comes after acting.
8. Honest concession (50-56 s): "that does not mean you can do it all today."
9. Hard cut on the last sentence + keyword call to action (63-69 s).

## Mechanism (counterfactual test)
- Retention engine: a complete, arguable premise at second 0.
- Save/share engine: one metaphor repeated ("this is you").
- Comment engine: keyword + private message.
- Amplifiers: the collage (classical paintings give weight to a simple idea; each card is a micro-change that restarts attention without moving the camera) and alternating a real face (trust) with velvet (emphasis). Without the talking head the confession is lost; without cards the rhythm is lost.

## Four extra references folded in (one idea each)
| Reference | Contribution |
| --- | --- |
| Match-cut tutorial reel | Public-library photos where the same motif (a circle) lands at the same point and size, 2-4 frames per image; ten public-domain libraries listed. |
| Film-trailer-style split screen | 2-3 strips, a giant condensed keyword in red with glow, thin subtitle per word. |
| Film-director collage | Ordered 16:9 strips that appear one after another on black, keyword centred. |
| Film-studio card reel | Words staggered around a card; big stacked words; small card on black. |

## Frame-level lessons from the build
- Giant text behind a subject disappears if the subject is wide: lower the size or let it cover just 1-2 letters.
- Cream on pale mist is unreadable (use ink).
- Arc text needs rotation -(theta + 90).
- A condensed keyword above about 230 px with 8 letters leaves the frame.
- Instagram throttles anonymous downloads (retry after 60-90 s); a hot-linked museum image API retired its old search endpoint (use `v1.1`); one museum blocks scripted downloads; a wiki media API returns 429 under bulk use.
- `rembg` on a whole painting can cut out only a shield; run it on a rectangle around the subject and keep the largest component. Two worker processes with a cache of 160 video frames exhausted memory; 48 frames did not.
