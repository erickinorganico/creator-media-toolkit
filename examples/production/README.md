# Four runnable production examples

Each example is a complete 20-second starter with four timed beats, an editable script, generated picture and sound, and caption delivery. The brickfilm generates a native Blender scene. The three vertical examples use Pillow for frame generation. All four use original geometric assets and synthesized cue sounds. The default exports have on-screen English text, a caption file, and a cue track. Supply a timed voice recording if you want spoken narration.

The [brickfilm](brickfilm/README.md#production-excerpt) and [educational cartoon](educational-cartoon/README.md#production-excerpt) also include excerpts from existing productions so you can compare the starter technique with a finished edit.

| Example | Animated preview | Full video |
| --- | --- | --- |
| [The Empty Curb](vertical-essay/README.md) | [![Editorial comparison](vertical-essay/preview.gif)](vertical-essay/README.md) | [MP4](vertical-essay/example.mp4) |
| [The Missing Bridge](brickfilm/README.md) | [![Four-camera brickfilm](brickfilm/preview.gif)](brickfilm/README.md) | [MP4](brickfilm/example.mp4) |
| [What If Clocks Stopped?](what-if/README.md) | [![Stick-figure scenario](what-if/preview.gif)](what-if/README.md) | [MP4](what-if/example.mp4) |
| [A Ramp for the Rover](educational-cartoon/README.md) | [![Character-led science](educational-cartoon/preview.gif)](educational-cartoon/README.md) | [MP4](educational-cartoon/example.mp4) |

## Run from the repository root

Use Python 3.10+, Pillow 10.1+, and FFmpeg with the libx264 and AAC encoders. The brickfilm also needs Blender 4.2+ on PATH and FFmpeg's subtitles filter. Use an existing Blender installation by passing `--blender /path/to/blender`.

```sh
python -m pip install -r examples/production/requirements.txt
python examples/production/render.py vertical-essay --output renders/vertical-essay
python examples/production/render.py brickfilm --output renders/brickfilm
python examples/production/render.py what-if --output renders/what-if
python examples/production/render.py educational-cartoon --output renders/educational-cartoon
```

Each command writes `video.mp4`, `captions.srt`, and `sound.wav`. The brickfilm also writes `scene.blend` and its 240 source frames. The three vertical outputs are 480×854. The brickfilm is 640×360. The starter cadence is 12 fps at four five-second beats.

To adapt the text, copy the example's `project.json`, edit the title and the four pairs of [narration, on-screen headline], and pass `--project /path/to/your-project.json`. Edit the corresponding drawing function or Blender scene when changing what happens on-screen. Record an optional WAV with each line beginning near 0, 5, 10, or 15 seconds and pass `--voice /path/to/voice.wav`. Use a new output folder when comparing variants.

Review each export at the full cadence and at phone size. Inspect the frames at 2, 7, 12, and 17 seconds, plus the boundaries. Confirm picture, sound, and caption durations:

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of compact renders/vertical-essay/video.mp4
```

The example shows a compact starting workflow. The linked skills explain how to extend this to a finished production with your own material, editor, sound, and delivery specifications.
