# A Ramp for the Rover

![Animated preview of A Ramp for the Rover](preview.gif)

[Watch or download the 20-second MP4 with sound](example.mp4).

### Production excerpt

![Frames from an existing educational cartoon](production-frames.jpg)

[Watch the eight-second excerpt](production-excerpt.mp4). The characters react to an unexpected change in the weather, then the edit cuts to a diagram of two air masses. Use that reaction-to-diagram handoff in your own episode: pose the question with the characters, then switch to the clearest visual explanation. The excerpt preserves the original picture edit and Spanish on-screen captions. Audio is omitted.

**Brief.** Pip needs to move a toy rover onto a platform. Compare a vertical step with a sloped route to the same height. Keep the same platform in every shot so the path is the variable.

| Time | Story function | Teaching action |
| --- | --- | --- |
| 0–5 s | Show the goal | Rover approaches the platform |
| 5–10 s | Let the first attempt fail | The rover reaches the step and stops |
| 10–15 s | Introduce a testable change | A ramp connects floor and platform |
| 15–20 s | Show the result | The rover follows the slope to the original height |

## Adapt it

1. Pick one concept children can observe and give an original character an immediate reason to discover it. Change [project.json](project.json) to script a goal, failed attempt, changed condition, and result.
2. Create a source note for the lesson. This example shows the geometric distance/height relationship and avoids claims about energy or real friction. If your episode adds quantitative outcomes, verify them before recording.
3. Update the `cartoon` drawing function in [render.py](../render.py). Keep anchors stable and make the obstacle, change, and result visible in the same screen space. Save reusable character poses separately when expanding the series.
4. [Render](../README.md#run-from-the-repository-root) and compare frames near 9 and 19 seconds. The second attempt should visibly end at the intended height. Review the episode with captions on a phone.

For a fuller episode, use [science scripting](../../../skills/character-led-science-script/SKILL.md), [episode direction](../../../skills/edu-episode-direct/SKILL.md), and [episode delivery](../../../skills/edu-episode-produce/SKILL.md).
