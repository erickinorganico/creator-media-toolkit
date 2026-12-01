# Worked edit for a 30-second tutorial

This cut uses the [desk-lamp example](desk-lamp.md) and the machine-readable [beat map template](../templates/retention-beat-map.csv). Record the initial and final monitor shots at the same exposure so the comparison demonstrates the result. Method: [fast-paced-retention-editing](../skills/fast-paced-retention-editing/SKILL.md).

## What the edit does

- A visible change at least every 3 s: the longest row below is 3.5 s, and each row says what changes.
- Burst, then normal, then hold: the opening and the three-angle reaction are bursts; the lift and the comparison are holds. No two holds are adjacent except around the planned silence.
- Cuts land on words, taken from the voice's word timings. Cut types are chosen by intent (match, insert, cut on action, cross cut, smash).
- Title text only in the first two rows. Captions are word by word, 1 to 3 words per group, placed clear of the hands and lamp.
- Sound by cause: contact and hinge sounds are real recordings; no whoosh at all; one true silence before the payoff; two J/L cuts; music ducked 10 dB under the instruction.

## Beat table

| Time | Viewer learns | Picture and cut | Sound |
| --- | --- | --- | --- |
| 0.0 to 1.8 | The glare can disappear | Match framing across before and after in one shot; title text on frame 1 | Voice from frame 1; tick on the change; no music |
| 1.8 to 4.0 | It is placement, not a purchase | Insert: hand points at the lamp, then the monitor (cut on the word "anything"); title leaves | Soft click on the point (3 frames early); pad enters at -26 dB; J-cut: next line starts 0.3 s early |
| 4.0 to 6.5 | The lamp aims across the screen | Cut wide to show the monitor and light together | Room tone |
| 6.5 to 9.0 | The glass bounces the light | Light cone draws on over the footage | Soft swell under the draw (no whoosh) |
| 9.0 to 12.0 | Sideways placement is the change | Cut on the hand lifting the lamp, then show where it lands | Real contact sound on the frame the base touches |
| 12.0 to 14.5 | Aim at the desk | Insert: the lamp head turning, then reveal the lit desk | Real hinge sound 30 ms early; L-cut: voice continues over the next shot; music ducked 10 dB |
| 14.5 to 17.0 | The desk stays lit | Cut to the desk and notebook, light even | None |
| 17.0 to 20.0 | It works from every angle | Cross cut: three angles of the monitor, 1 s each | Tick on each angle |
| 20.0 to 21.0 | (the viewer inspects) | Return to the first angle and hold | One second of true silence |
| 21.0 to 23.5 | The comparison holds | Matched before/after, wipe reveals the clean half | Low thud as the wipe lands; pad back at -22 dB |
| 23.5 to 26.5 | The result is readable | Hold on the split; two caption groups; drift of at most 1.02 to 1.06 | Room tone |
| 26.5 to 30.0 | What to do next | Composed hero frame; last 1 s held with a micro-movement; same first frame for a loop | Soft ding; pad out over 1.2 s |

## Verify

```sh
python tools/pacing-report/pacing_report.py final.mp4 --max-static 3 --beats templates/retention-beat-map.csv --json pacing.json
ffmpeg -nostats -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
```

Then watch it three ways: muted (is the takeaway clear?), audio only (are the key syllables clear, does the silence exist?) and at phone size (are captions and the comparison readable?). If one change needs emphasis, try holding the comparison longer before adding an effect.
