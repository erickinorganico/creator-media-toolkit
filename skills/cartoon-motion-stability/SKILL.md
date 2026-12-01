---
name: cartoon-motion-stability
description: "Prevent and fix vibration, repetitive bouncing and involuntary jumps of 2D cartoon characters built from atlases, poses or rigs, while keeping deliberate gestures and fast cutting. Separates camera, body, face and background effects, forbids driving the whole body from audio loudness, defines silent-performance mode, registers drawings on stable pivots, and measures before/after with a portable gesture-window report (tools/cartoon-motion-stability/motion_report.py, tested). Use when characters 'seem to vibrate', when adding voices to a silent animatic, or before delivering a pose-atlas episode."
---

# Stable cartoon motion

Use when animating 2D characters made of pose atlases or rigs, or when reviewing involuntary shaking. Keep the renderer, the drawings, the acting and the authorized scope. An expressive movement or a fast cut is not a defect by itself.

## When to use / when not

- Use: "the characters seem to vibrate", a bobbing that follows the audio, mouth swaps that move the whole head, double faces from crossfading drawings, before adding real voices to a silent animatic.
- Not for: paths of arms touching objects ([ik-arm-contact](../ik-arm-contact/SKILL.md)); 2.5D parallax stretching ([depth-camera-2-5d](../depth-camera-2-5d/SKILL.md)); full per-frame QA of a code-drawn engine ([code-animation-qa](../code-animation-qa/SKILL.md)).

## Inputs and tools

- A preview at delivery frame rate and an engine that can dump per-frame anchors (a registered point per character: neck root, chin pivot, ear root) and the active cel/drawing id.
- `python tools/cartoon-motion-stability/motion_report.py windows.json [--baseline before.json]` (Python 3.10+, standard library; `--help` explains the JSON).
- ffmpeg for frame strips: `ffmpeg -ss 12 -t 1 -i preview.mp4 -vf "fps=30,scale=270:480,tile=10x3" strip.jpg`.

## Separate the signals

1. **Silent test (no voice):** do **not** fabricate a periodic envelope to fake speech. Hold expressions and time gestures by intention. If provisional mouths are shown, changing them must not move the whole silhouette.
2. **With real voice:** decouple lips, body gesture and camera. Instantaneous audio energy must not bounce the body. If an envelope drives a mouth, use windows/hysteresis and dwell times suited to speech; do not impose a universal rate and do not flatten consonants.
3. **A nod happens for an intention or phrase**, not for every threshold crossing of the volume. Do not stack bob, pop, jump, breathing and sway on the same transform.
4. **Register drawings of one pose on a stable pivot and scale.** Mouth and eye variants must not move the torso, ears or horn. If they cannot be registered, animate the face region separately or hold one variant until proper pieces exist. **Never crossfade two registered images**: it produces double faces.

## Procedure

1. **Locate intervals** and classify: transform, mis-registration between drawings, camera, texture/grain, or frame pacing. Inspect a **sequence**; one image per shot cannot show vibration.
2. **Design continuous anticipation, path and settle**, with held poses between gestures. Adjust duration/amplitude to on-screen size. Do not fix it by freezing all acting or slowing the whole video.
3. **Compare before/after on the same gesture windows.** Exclude cuts and deliberate intention changes, but do **not** exclude the faulty alternations. Measure registered roots/points when they exist; centers of head boxes are only an approximation when expressions change.
4. **Measure** displacement, speed, fast reversals and cel alternation with `motion_report.py`. Do not turn one episode's values into universal limits.
5. **Watch the MP4 at real speed**: anticipation/settle sequences and cuts. Also verify framing and **determinism after seek** (`render(t)` must give the same drawing for a given t regardless of playback order). A geometric PASS does not prove naturalness or approval.
6. Keep camera and movements smooth at the renderer's cadence. A two-frame-hold aesthetic does not justify registration jumps between mouths.
7. Create a **new version**; keep the old one. Log cause, time, fix and evidence in the existing dossier. Do not add voices, services, publication or outside consults just by applying this skill.

### Measuring

`windows.json` (one window per gesture, same windows before and after):
```json
{"windows": [{"id": "nod-line-03", "samples": [
   {"t": 12.000, "x": 540, "y": 1210, "cel": "F:0"},
   {"t": 12.033, "x": 541, "y": 1208, "cel": "F:0"}]}]}
```
```bash
python tools/cartoon-motion-stability/motion_report.py after.json --baseline before.json
# window | cel switches | P95 px/step | max px/step | fast Y reversals
```
Reported: `cel_switches`, `p95_displacement_px`, `max_displacement_px`, `p95_speed_px_s`, `y_reversals_above_threshold` (per-step vertical moves of at least `--min-reversal-px`, default 2, flipping sign; a descriptive threshold that depends on scale and cadence).

## Montage / rhythm and sound design

Cuts stay fast: stability is about the character inside a shot, not about cutting less. Nods and settles should land on phrase boundaries and key words (see [edu-episode-direct](../edu-episode-direct/SKILL.md)). Do not use sound effects to hide jitter.

## Review criteria

| Check | Pass when |
| --- | --- |
| Silent performance | No automatic cel alternation at 15 Hz-like rates; zero automatic cel switches in held expressions |
| Fast reversals | Count of fast vertical reversals per gesture window falls to about 0 after the fix (source case: 38 -> 0) |
| Displacement | P95 and maximum per step drop to what the gesture needs (source case: P95 31.29 -> 2.06 px/frame, max 92.16 -> 3.64) |
| Registration | Mouth/eye variants do not move torso, ears or horn |
| Real speed | The MP4 reads as intended at 1x; seek is deterministic |
| Dossier | New version, old kept; cause, fix and evidence written |

## Proven vs experimental

- **Proven in production (measured by script on one episode, human feedback triggered the fix):** root cause was a fabricated square-wave envelope (`0.10 if sin(i*0.8) > 0.05 else 0.002`, sampled at 30 samples/s) that the engine used to swap whole atlases at 15 Hz, move the body and detect new phrases; the MP4 frame rate was not the problem. The repaired version used a silent-performance flag, null envelopes, sustained expressions, no energy bob/pops, one slight continuous nod per intervention, a small 4.8 s breath and longer anticipations. Measured on 20 gesture windows (979 steps per version): automatic cels 222 -> 0, fast vertical reversals 38 -> 0, P95 head-center displacement 31.29 -> 2.06 px/frame, max 92.16 -> 3.64. Selected windows excluded cuts and intention changes.
- **Experimental / not certified:** the specific timings (4.8 s breath, nod length) are decisions of that version, not recipes. These data do not certify a complete animation and do not replace human judgement.
- **Not verified:** behavior when real voices are integrated (the case required animating the mouth separately and reviewing at real speed); a full-episode comparison.

## Worked example (invented)

A preview shows the heroine "shaking" in the 6-9 s shot. `windows.json` has 3 windows at 30 fps on the neck-root anchor. Before: 11 cel switches, 14 fast reversals, P95 14.8 px/step. Cause: the mouth drawings of the pose are registered 6 px apart and the body bob follows the voice envelope. Fix: register the mouth cels on the chin pivot, remove the energy bob, keep one nod per phrase. After: 0 cel switches in held expressions, 1 reversal, P95 2.2 px/step. Watch at 1x; keep v1, ship v2 and record the numbers.
