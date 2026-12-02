# What If Clocks Stopped?

### Production excerpt

![Four frames of a speculative scene that cuts from a prop to a wider context](production-frames.jpg)

[Watch the seven-second excerpt](production-excerpt.mp4). Start on the held envelope and read both characters' reactions before the cut widens the context. Try the same staging with another ordinary prop that makes a speculative choice visible. The excerpt is silent and cropped to the original picture area.

![Animated preview of What If Clocks Stopped?](preview.gif)

[Watch or download the short MP4 with sound](example.mp4).

**Brief.** Explore how two neighbors would agree on a meeting time if their wall clocks stopped. The premise, characters, and outcome are fictional. Treat the conclusion as a choice made by these characters.

| Time | Story function | Picture |
| --- | --- | --- |
| 0–3.15 | Premise | Stopped clock |
| 3.15–7.5 | First attempt | Failed call, then the shadow cue |
| 7.5–11.05 | Complication | Cloud hides the cue |
| 11.05–19.55 | Shared rule | Bell and reaction; opening clock returns for the loop |

## Adapt it

1. Write one changed condition and one character decision that follows from it. In [project.json](project.json), keep the premise, first response, complication, and payoff as separate beats.
2. If you use real facts to support the setup, source them in the [brief](../../../templates/brief.md). Label inventions, speculative outcomes, or simulations in both the captions and scene context.
3. Modify the `what_if` drawing function in [vertical_scenes.py](../vertical_scenes.py). Give each step a readable physical signal. To shift to collage, retain the four cues and replace the geometry with cleared layered images.
4. [Render the example](../README.md#run-from-the-repository-root). With the sound off, check that the first response fails for a visible reason and the solution addresses that failure.

See the [what-if writing guide](../../../skills/what-if-script/SKILL.md) for expansion to a longer film.


## Reproducible review

Final delivery: 1080x1920, 30 fps. The default has captions and action-linked synthesized effects, with **no spoken voice**. Estimated word positions are marked in `timeline.json`; real alignment and human listening/acting review remain pending. See the [shared voice workflow](../README.md#run-from-the-repository-root).

Inspect the opening, every shot boundary ±1 frame, the consequence and the closing frame. Check phone-size captions, clipping, a muted pass, and an audio-only pass. A passing codec check does not approve acting or the lesson.

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact video.mp4
ffmpeg -i video.mp4 -af ebur128=peak=true -f null -
```

Arms use the portable two-bone IK solver. Review the failed call, the cloud, the motivated push-in, the bell, and the last 0.4 s returning exactly to the opening clock. Beat lengths are estimated at 2.5 words/s plus a 0.35 s pause; the tail is 3.7 s after the last estimated word.
