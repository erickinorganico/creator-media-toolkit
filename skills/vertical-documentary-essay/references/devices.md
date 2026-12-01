# Device recipes (numbers from the reference project)

All timings are seconds in a 30 fps HyperFrames timeline. Add `immediateRender:true` to every `fromTo`.

| Device | Build | Timing / easing | Check |
| --- | --- | --- | --- |
| Flash opening | 3 full-bleed shots, `.cam` scale 1.15-1.25 down to 1.0-1.07 (change over the shot), then pure black | each 0.13-0.27 s, all done before 0.67 s, `ease:"none"` | the first frame already identifies the subject |
| Assembling phrase | `.ln` centred on black, one clip per state ("If you need" -> "If you need coffee" -> ...) | a new state exactly at each word start | reset (new phrase) at idea changes |
| Archive montage | full-screen photo/video in `.cam`, alternate zoom 1.00 -> 1.08 and 1.08 -> 1.00 | cuts about 0.5 s, `none` | no text except keywords |
| Giant word | video per word with `.big` on top | 1.2-1.3 s per word | contrast on bright footage: add `.dim` (28 % black) |
| Document + highlighter | paper sheet (encyclopedia, recipe, form) enters `y:260, rotation:6 -> y:0, rotation:-2`; push-in to scale 1.18; `.hl` `backgroundSize 0% -> 100%` | enter 0.55 s `expo.out`; highlight 0.45 s `power2.out` exactly on the spoken word | show the whole document first, then the crop |
| Print collage | 5-6 `.print` paper-framed photos from the edges (`x/y +-300 -> 0`) around a central phrase | one every 0.22 s, 0.45 s `expo.out` | introduce layers in reading order |
| Phone / to-do | hand-held phone video with push-in; list slides `y:-520` (`power1.in`); sticky `.slip` notes fall (`y:-820, rotation:-30 -> 0 / -20`, `power2.in`); red `.badge` grows `back.out(3)` | per beat | notes never cover the phone face |
| Notification | `.note` card, `opacity 0, x 60 -> 1, 0` | 0.35 s `expo.out`, one per phrase | text written as the narrator's self-messages |
| Pivot | cut to total black; SVG stroke `stroke-dashoffset 1700 -> 0`; word `scale 0.2 -> 1.15` `back.out(3)`, then `scale 7` `power3.in`; radial halo | stroke 0.8 s | music dips here; silence before the hit is allowed |
| Light window with halo | `.win` white with traffic-light `.bar` on `.glow`; player progress bar `scaleX`; portrait `scale 1.3 -> 1` `expo.out`; book rises rotated | per beat | window legible, glow does not wash faces |
| Satire | cut-out photo-montage cards `scale .82, y 40 -> 1, 0` `expo.out`; background rotates `0 -> 25 deg` linear; stickers `back.out(3)` | per beat | label as satire where needed |
| Close | white background, one small centred object (slow-motion), serif black text on both sides, channel name | hold 3+ s | object centred, text legible |
| Accent flash (global) | full-screen warm radial | `opacity 0.4-0.9 -> 0` in 0.28 s `power2.out`; about 8 per 100 s | only on strong section changes |
| Caption track | Roboto 500, `#ecd828`, `top:1480px`, 900 px wide, 2-5 words per block | on word timings | check against current platform overlays |

Section length 5-15 s. Cut every 0.4-1.3 s while enumerating.
