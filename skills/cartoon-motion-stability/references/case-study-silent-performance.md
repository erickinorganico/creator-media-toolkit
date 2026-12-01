# Case study: a silent animatic that "vibrated" (one produced episode)

**Report from the owner:** "There are moments where the characters even seem to vibrate from how fast they move."

**Diagnosis.** In the preparation script of the first version, a fake voice envelope was written as a square wave: `0.10 if sin(i * 0.8) > 0.05 else 0.002`, 30 samples per second. The engine used that signal to:
1. swap whole character atlases at about 15 Hz,
2. displace the body (energy bob), and
3. detect "new phrases" (which triggered automatic nods).
The MP4 frame rate was not the cause.

**Repair (second version).**
- `silentPerformance: true`: null envelopes, sustained expressions, no energy bob or pops.
- One slight, continuous nod per intervention; a small breathing cycle of 4.8 s; longer anticipations.
- These timings are decisions of that version, not recipes for any character.

**Measurement.** 20 gesture windows, 979 steps per version, cuts and intention changes excluded:

| Metric | Before | After |
| --- | --- | --- |
| Automatic cel switches | 222 | 0 |
| Fast vertical reversals | 38 | 0 |
| P95 head-center displacement (px/frame) | 31.29 | 2.06 |
| Max displacement (px/frame) | 92.16 | 3.64 |

Evidence kept: the new director script, the verification script and a before/after JSON (names are project-specific). These figures do not certify the whole animation and do not replace human judgement.

**When voices are integrated.** Register and animate the mouth separately from the body; review the acting at real speed; do not convert loudness into movement of the whole character. A repair is technical: keep the art direction and credit real authorship of later improvements.

**Takeaways**
1. A fake periodic signal is worse than silence: hold expressions in a silent test.
2. Measure on windows chosen *before* the fix and reuse the same windows after.
3. Count cel alternation: it is the cheapest detector of mis-registered variants.
4. Keep both versions and write the cause in the dossier.
