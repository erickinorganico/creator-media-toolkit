# The Empty Curb

![Animated preview of The Empty Curb](preview.gif)

[Watch or download the 20-second MP4 with sound](example.mp4).

### Production excerpt

![Four frames from a montage built around recurring paintings and timed words](production-frames.jpg)

[Watch the four-second excerpt](production-excerpt.mp4). From 00:00 to 00:02, the short holds a large word over a painting before switching the image as the idea changes. From 00:02 to 00:04, a darker image introduces contrast and the landscape returns as a visual refrain. Study the fixed text anchor across the cuts, then try the same device with your own cleared imagery. The excerpt is silent and retains the original Spanish typography.

**Brief.** Demonstrate how the same curb can serve different uses at different times. The street is an original schematic, and the parking and loading cases are hypothetical. No traffic, policy, or usage statistics are implied.

| Time | Editorial job | Picture and cut |
| --- | --- | --- |
| 0–4.2 | Ask the thesis question | Reveal curb, add label, pulse the boundary |
| 4.2–9.6 | First use | Car enters, settles, adds a tag and a dim marker |
| 9.6–14.1 | Second use | Loading door cue and a second arrival |
| 14.1–20 | Resolve | Schedule fills, labels appear, final hold |

## Adapt it

1. Choose a question and one observable contrast. Put the four script lines and supporting headlines in a copy of [project.json](project.json).
2. Keep one visual anchor across the comparison shots. Change the `essay` drawing function in [vertical_scenes.py](../vertical_scenes.py) for your evidence. Use your own cleared footage or graphics and track the rights in the [credits template](../../../templates/asset-credits.csv).
3. Record or rehearse the narration. Leave room to inspect the diagram, and align a visual cut to the first word introducing each alternative.
4. Run the [renderer](../README.md#run-from-the-repository-root). At 7 and 12 seconds verify the curb holds its position. At 17 seconds verify the final graphic clarifies the thesis without relying on narration.

For footage, animated documents, word cues, and a full-size finishing pass, use [vertical documentary essay](../../../skills/vertical-documentary-essay/SKILL.md).


## Reproducible review

Final delivery: 1080x1920, 30 fps. The default has captions and action-linked synthesized effects, with **no spoken voice**. Estimated word positions are marked in `timeline.json`; real alignment and human listening/acting review remain pending. See the [shared voice workflow](../README.md#run-from-the-repository-root).

Inspect the opening, every shot boundary ±1 frame, the consequence and the closing frame. Check phone-size captions, clipping, a muted pass, and an audio-only pass. A passing codec check does not approve acting or the lesson.

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact video.mp4
ffmpeg -i video.mp4 -af ebur128=peak=true -f null -
```

Compare the curb band at 7 and 12 seconds before the finishing pass: its position and pixels must match. Text uses a 50-design-unit left margin (112.5 final pixels); phrase captions sit around y=1305. Keep platform UI clear below the caption. The last graphic explains the schedule without audio.
