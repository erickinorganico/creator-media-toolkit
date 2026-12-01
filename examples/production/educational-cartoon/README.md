# A Ramp for the Rover

![Animated preview of A Ramp for the Rover](preview.gif)

[Watch or download the 20-second MP4 with sound](example.mp4).

### Production excerpt

![Frames from an existing educational cartoon](production-frames.jpg)

[Watch the eight-second excerpt](production-excerpt.mp4). The characters react to an unexpected change in the weather, then the edit cuts to a diagram of two air masses. Use that reaction-to-diagram handoff in your own episode: pose the question with the characters, then switch to the clearest visual explanation. The excerpt preserves the original picture edit and Spanish on-screen captions. Audio is omitted.

**Brief.** Pip needs to move a toy rover onto a platform. Compare a vertical step with a sloped route to the same height. Keep the same platform in every shot so the path is the variable.

| Time | Story function | Teaching action |
| --- | --- | --- |
| 0–4.4 | Want and decision | Rover starts against the step; Pip orders full speed |
| 4.4–9.08 | Failure and reaction | Rover flips; the scuff mark remains |
| 9.08–15.28 | Changed condition | Pip proposes a longer route; drawn comparison and ramp |
| 15.28–20 | Result | Same height along the longer path; one punch zoom and a hold |

## Adapt it

1. Pick one concept children can observe and give an original character an immediate reason to discover it. Change [project.json](project.json) to script a goal, failed attempt, changed condition, and result.
2. Create a source note for the lesson. This example shows the geometric distance/height relationship and avoids claims about energy or real friction. If your episode adds quantitative outcomes, verify them before recording.
3. Update the `cartoon` drawing function in [vertical_scenes.py](../vertical_scenes.py). Keep anchors stable and make the obstacle, change, and result visible in the same screen space. Save reusable character poses separately when expanding the series.
4. [Render](../README.md#run-from-the-repository-root) and compare frames near 9 and 19 seconds. The second attempt should visibly end at the intended height. Review the episode with captions on a phone.

For a fuller episode, use [science scripting](../../../skills/character-led-science-script/SKILL.md), [episode direction](../../../skills/edu-episode-direct/SKILL.md), and [episode delivery](../../../skills/edu-episode-produce/SKILL.md).


## Reproducible review

Final delivery: 1080x1920, 30 fps. The default has captions and action-linked synthesized effects, with **no spoken voice**. Estimated word positions are marked in `timeline.json`; real alignment and human listening/acting review remain pending. See the [shared voice workflow](../README.md#run-from-the-repository-root).

Inspect the opening, every shot boundary ±1 frame, the consequence and the closing frame. Check phone-size captions, clipping, a muted pass, and an audio-only pass. A passing codec check does not approve acting or the lesson.

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact video.mp4
ffmpeg -i video.mp4 -af ebur128=peak=true -f null -
```

Inspect 0.00 (rover against the step), 0.20 (mouth entry), 4.60 (flip and scuff), 12.80 (drawn comparison), 16.40 (arrival) and 19.20 (persistent scuff). There are 12 shots with a mean length of 1.67 s. Pip uses stable pose anchors and word-window mouth shapes; the rover flip and scuff are story consequences, not energy or friction claims.
