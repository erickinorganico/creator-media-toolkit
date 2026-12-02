# Four runnable production examples

Each example is a complete short starter with four story beats, an editable script, generated picture and sound, and caption delivery. The brickfilm generates a native Blender scene. The three vertical examples use Pillow for frame generation. All four use original geometric assets and synthesized cue sounds. The default exports have on-screen English text, a caption file, and a cue track. Supply a timed voice recording if you want spoken narration.

Each route includes a short production excerpt alongside the runnable starter. Use the notes to compare an editing choice in an existing cut with the editable version of the technique.

| Production excerpt | Technique to study |
| --- | --- |
| [Visual essay](vertical-essay/README.md#production-excerpt) | Hold a steady text anchor across changes in imagery |
| [Brickfilm](brickfilm/README.md#production-excerpt) | Change shot scale when the assembled figure takes focus |
| [What-if story](what-if/README.md#production-excerpt) | Give a speculative choice a visible prop and readable reactions |
| [Educational cartoon](educational-cartoon/README.md#production-excerpt) | Switch from character reaction to a diagram that answers the question |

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

Vertical commands write `video.mp4`, phrase-level `captions.srt`, `timeline.json`, and `rest.wav` (synthesized placeholder effects). Final exports are 1080x1920 at 30 fps; `--draft` uses 480x854 at 12 fps. The brickfilm writes `sound.wav`, `scene.blend`, `cues.json`, and 240 odd-numbered source frames, delivered at 24 fps on twos. Its presets are `--quality draft` (640x268 picture on 640x360), `standard` (1280x536 on 1280x720), and `final` (1920x804 on 1920x1080). Cycles is the default; `--engine EEVEE` requires compatible graphics drivers. FFmpeg needs the libass subtitles filter for the brickfilm.

Copy a `project.json`, edit its timed beats, lines, shots and cue sheet, then pass `--project path/to/project.json`. Legacy `[narration, headline]` pairs still load at five-second intervals. Vertical scene functions live in [vertical_scenes.py](vertical_scenes.py); timeline and audio delivery live in [vertical_render.py](vertical_render.py). The shared command remains [render.py](render.py).

The defaults include **no voices**. Caption and mouth timings are estimates, labelled in `timeline.json`; they do not demonstrate forced alignment. For real voice production, record first, align words locally, put `words: [{text, start, end}]` in each line, and adjust beat/shot starts to the aligned words. A line's `end` must cover its supplied words. `--voice file.wav` accepts one pre-timed track. `--voice-dir directory` accepts one PCM WAV per line ID (`01.wav`, etc.), measures line lengths, mixes a voice stem, and rejects overlapping or overlong takes. Word positions remain estimated unless explicitly supplied. Retiming a long take requires updating the project and shots; it never silently moves a cut.

```sh
python examples/production/render.py educational-cartoon --output renders/cartoon-voice --voice-dir takes
python -m unittest discover -s examples/production -p test_timeline.py
```

These are simple geometric technique demonstrations. The final vertical frames are antialiased enlargements from a 480-wide design canvas; they are not full-detail character artwork. Sound cues are synthesized stand-ins, not recorded foley. Human listening, acting review and production voice alignment remain pending. Keep that distinction when adapting the examples.

Review each export at the full cadence and at phone size. Inspect the frames at 2, 7, 12, and 17 seconds, plus the boundaries. Confirm picture, sound, and caption durations:

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of compact renders/vertical-essay/video.mp4
```

The example shows a compact starting workflow. The linked skills explain how to extend this to a finished production with your own material, editor, sound, and delivery specifications.
