# Plan file (generic) and what the original scripts did

A plan is one JSON file that drives the whole build, so every change is made in the plan and rebuilt.

```json
{
  "title": "Short essay (19.4 s)",
  "duration": 19.4,
  "voice": {"src": "assets/voice.mp3", "transcript": "words.json", "start": 0},
  "sections": [
    {"id": "opening", "kind": "images", "label": "Opening: human greatness", "start": 0, "end": 9.7, "grade": "colour",
     "shots": [
       {"t": 0.00, "src": "assets/real/launch.mp4", "seg": 616, "zoom": [1.0, 1.06], "speed": 0.6},
       {"t": 0.40, "src": "assets/real/launch.mp4", "seg": 616.24, "zoom": [1.55, 1.62], "speed": 0.6, "trans": "zoomin", "frames": 6},
       {"t": 0.80, "src": "assets/paintings/wanderer.jpg", "from": [0.5, 0.42], "to": [0.5, 0.38], "zoom": [1.0, 1.3], "trans": "fadewhite", "frames": 4},
       {"t": 1.70, "src": "assets/real/people.mp4", "seg": 16, "x": 0.45, "speed": 0.6, "trans": "hblur", "frames": 5}
     ],
     "occlusions": [{"name": "rocket", "type": "object", "from": 0, "to": 0.8, "x": [430, 1080], "only_x": [500, 735], "complete": true}]},
    {"id": "turn", "kind": "black", "start": 9.7, "end": 13.9,
     "groups": [["BUT*"], ["IF WE", "ARE HONEST"], ["BETWEEN", "LUXURY*"]]},
    {"id": "return", "kind": "images", "start": 13.9, "end": 18.5, "grade": "bw", "shots": []},
    {"id": "final", "kind": "final", "start": 18.5, "end": 19.4, "word": "WAS", "image": "assets/bust.png", "loop": true}
  ],
  "music": [
    {"src": "assets/music.mp3", "label": "opening", "start": 0, "end": 9.45, "from": 11.3,
     "volume": [[0, 0.42], [0.3, 0.22], [8.6, 0.18], [9.3, 0.2], [9.45, 0]]}
  ],
  "sfx": [
    {"src": "assets/sfx/rumble.wav", "t": 0, "volume": 0.38},
    {"src": "assets/sfx/impact-turn.wav", "t": 9.756, "volume": 0.4, "dur": 1.4, "fade": 1.0},
    {"src": "assets/sfx/impact-final.wav", "t": 18.86, "volume": 0.5, "dur": 0.54, "fade": 0.5}
  ]
}
```
Shot keys: video `seg` (start second in the source), `x`/`y` (framing 0-1), `zoom` [start, end], `speed`; painting `from`/`to` (centres 0-1) and `zoom`; transition `trans` (`zoomin`, `hblur`, `fadewhite`, `smoothup`, `smoothleft`, `fade`, `cut`) with `frames` (overlap, minimum 2).

## What the original build script did
1. **Shots**: video shots crop to 9:16 at the requested centre, slow with `setpts=PTS/speed`, scale to 2x, `zoompan` with `z='1+(z1/z0-1)*on/(frames-1)'` centred, `unsharp` if the source is 720p or less; painting shots are rendered frame by frame with an eased crop box (`e = 1-(1-a)^2.2`) and bicubic resize. Each shot gets `frames = round((next_t - t)*fps) + next.overlap` frames; all shots are joined with an `xfade` chain (`offset = shot.t`).
2. **Legibility band** for difference-blend words (see SKILL).
3. **Occlusions**: render the cut-out over each montage frame; write a VP9 WebM with alpha (`alpha < 48` set to 0 to avoid near-transparent veils); render a red-background QA tile at first, middle and last frames.
4. **Grade** written per section (and for the loop frame).
5. **Text sections** and `index.html` written from the plan (this overwrites hand edits).
6. **Loop**: the end fades into the first frame.
7. **Test mix** (audio only) measures LUFS, true peak and voice minus bed per 0.5 s window; windows under +7 dB are listed.

## What the planner decided by itself
Turn, black length, return, final word; shots cut on word starts every 0.45-1.0 s chosen from a library catalogue by tags matched to what is said (no repeats; opening epic, return intimate); the last shot before the turn and a few short ones as push-in punches; music entries on the track's own hits (silence about 0.4 s before the turn); effects: rumble at the start, whoosh on blurred transitions, reverse cymbal before zoom-ins, riser 2.4 s before the turn, impact on the turn word, big whoosh on return, low hit on the longest word of each image section, low drop and final impact after the last word. It is a draft: look at it.
