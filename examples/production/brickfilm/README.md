# The Missing Bridge

![Animated preview of The Missing Bridge](preview.gif)

[Watch or download the 20-second MP4 with sound](example.mp4).

### Production excerpt

![Frames from an existing brickfilm](production-frames.jpg)

[Watch the six-second excerpt](production-excerpt.mp4). Observe how the wide shot holds the assembly in view, then cuts closer once the completed figure becomes the subject. Use that change in shot scale to introduce the payoff in your own cut. This excerpt preserves the original picture edit and omits audio.

**Brief.** An original brick-built courier comes to a gap, waits as a bridge slides into place, then crosses. The set, bridge, and character are constructed in code from boxes and cylinders.

| Time | Frames | Camera and action |
| --- | --- | --- |
| 0–5 s | 1–60 | Establish the platforms and the courier approaching |
| 5–10 s | 61–120 | Cut closer and hold the courier at the edge |
| 10–15 s | 121–180 | Look down as the bridge seats across the gap |
| 15–20 s | 181–240 | Cut wide for the crossing and hold the landing |

## Adapt it

1. Render using the [Blender command](../README.md#run-from-the-repository-root). Open the generated `scene.blend` to inspect the courier rig, bridge, and camera markers.
2. Replace colors, shapes, and proportions in [scene.py](scene.py). Change camera locations with the `camera` calls. Update the list of position keyframes when you change the length of the crossing.
3. Keep the bridge seated before the first crossing pose. Check with a side camera that the parcel remains attached and that the scene maintains the same screen direction.
4. Update the English captions in [project.json](project.json), rerender into a new folder, and review frames 60/61, 120/121, and 180/181 before using the full edit.

See [3D brick animation](../../../skills/lego-3d-animation/SKILL.md) and [multicamera editing](../../../skills/lego-dynamic-edit/SKILL.md) for a larger production.
