# Measuring a hook

A hook is a hypothesis about attention. Treat reference videos as evidence about what exists, not proof of why it worked, and treat your own tests as the only evidence about your audience.

## What to look at

| Checkpoint | Question | Where to read it |
| --- | --- | --- |
| First seconds | did viewers stay past the first 3 s? | platform retention graph; for Shorts the "viewed vs swiped away" figure when it exists |
| 30 s | did the promise hold the viewer through the first act? | retention at 30 s (a short video: the share still watching at the midpoint) |
| End | did the payoff land? | average percentage viewed; rewatch or loop rate when shown |
| Next video | did the hook cost you trust? | bounce and retention on the next upload (a hook that over-promises is penalised again) |
| Actions | did the CTA and the hook produce comments or saves? | comments per 1000 views, saves and shares per 1000 views |

Change one thing at a time between versions (the first three seconds, the title, or the cover), keep the body the same from the second where the alternatives rejoin, and record the result with its date.

## Muted and frame checks (before publishing)

1. Export and watch the first 3 seconds with the sound off. Can you say what the video promises?
2. Extract the first frames at 0, 0.25, 0.5, 1, 2 and 3 s as a contact sheet:

```sh
for t in 0 0.25 0.5 1 2 3; do ffmpeg -v error -y -ss $t -i final.mp4 -frames:v 1 -vf scale=270:-1 h_$t.png; done
ffmpeg -v error -y -i h_0.png -i h_0.25.png -i h_0.5.png -i h_1.png -i h_2.png -i h_3.png \
 -filter_complex "hstack=inputs=6" hook_strip.png
```

3. Check that there is no black or empty frame longer than 0.3 s: `ffmpeg -i final.mp4 -vf "blackdetect=d=0.1:pix_th=0.1" -an -f null - 2>&1 | grep black_`.
4. Check that the cover frame and the first frame agree.

## Reading reference videos honestly

If you borrow structure from other creators' outlier videos (see [shortform-research](../../shortform-research/SKILL.md) and [`tools/shortform-research`](../../../tools/shortform-research/README.md)):

- Compute each video's views against that account's own median over the same window (an outlier is a multiple of its own baseline, for example in the last 21 days), and compare engagement per 1000 views within one platform and one window. Do not rank across platforms or mix paid and organic.
- Record the hook source for each video: what is **spoken**, what is **on screen**, or unknown. A caption is not the video's opening; do not log it as a hook.
- Look at the video: contact sheets of frames at 1 s, frames of the hook every 0.25 s with the word spoken in each, the cut list (`ffmpeg ... select='gt(scene,0.25)',showinfo`) and a transcript with word times. Say which parts you saw and which you inferred.
- Repeated formats across different creators are candidates, not causes. A sample of outliers has selection bias; one huge number against a small account's median can be a ratio in the thousands and still say little about a different channel.
- Keep views and engagement from the same capture date. A sample of different ages is not a sample of equal-age results.
- Borrow the mechanism, not the words, the characters or the footage. Do not copy copy.

## A/B for the opening

1. Produce the winner and two alternatives from different mechanisms; they share the same body from the agreed second.
2. Publish as separate uploads on comparable days and times, or use the platform's own test where it exists. On YouTube, as of the sources (late 2026): a title-only or title-plus-cover test, up to three options, can run about two weeks, runs from the desktop studio, is not available for Shorts, ends if you change the title or cover while it runs, and picks the winner by watch time. Check current platform rules before relying on this.
3. Define the metric before you look: retention at 3 s and at 30 s, then average percentage viewed. Do not pick the metric after.
4. Record the family that won, the margin and your hypothesis. After about five tests, let the family that wins most lead your candidate list for that series.

## Honest reporting

State what you measured and what you only assumed. "The hook passes the muted test and fills the payoff map" is a fact. "This will perform" is not. Do not report a retention score you did not measure.
