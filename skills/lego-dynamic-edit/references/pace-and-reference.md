# Pace numbers and where they come from

## What was measured

- A fan trailer in the style of a stylised animated feature, rebuilt in bricks, measured with ffmpeg scene detection: 103 shots in 158 s, median 1.1 s, mean 1.5 s, frame 2.40:1, motifs that return, black frames between acts.
- The accepted cut of a 5-minute explainer: 179+ multicamera shots, voice-paced, presenter in frame more than half of the time.
- The first two cuts of that explainer were rejected: v1 had 70 shots of 4-10 s with text cards ("extremely boring"), v2 had 179 shots but visual errors (seams, a hollow phone, a floating head, wrong clothes).

## How to measure a reference yourself

```
ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep pts_time
```
Take the differences of consecutive `pts_time` values: shot lengths. The median is the number to copy; the mean is pulled up by title cards. Do not copy characters, sets or designs from a reference, only the grammar (shot length, motif return, where the black frames fall).

## Using the numbers

| Situation | Shot length |
|---|---|
| Narration explaining an idea | 1.2-2.8 s, follow the voice |
| Lips to camera | 2.5-4 s, only inside the sync window |
| Gag payoff | 3-4 s (hold), preceded by quick shots |
| Insert of an object the voice names | 0.8-1.4 s |
| Still of 3 frames | at most 1.5 s, as a hit |
| Act break | black 0.1-0.25 s drawn inside an existing segment |

Treat these as defaults. A calm piece (a poem, a slow reveal) can sit above them on purpose; the validator warns, you decide.

## Why cut on motion

Every shot of one action shares the animation, so cutting between cameras at the same source time continues the movement. A cut on motion hides the edit; a cut on a held pose draws attention to it. When the cut must be visible (a smash cut for a gag), make it on a pose change and announce it with a sound.
