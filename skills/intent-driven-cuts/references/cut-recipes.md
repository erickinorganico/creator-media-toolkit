# Cut recipes (ffmpeg)

Each recipe was run once on synthetic clips with FFmpeg 6.1 while writing this page (the J-cut, the 107.5% crop and the flash fade); adapt the numbers to your footage and look at the result. Always preview a join as a strip: `python3 tools/edit-review/edit_review.py strip out.mp4 --cuts T --before 6 --after 6`.

## Straight cut and baseline

Cut from exact times, re-encoding so the cut is frame accurate:

```sh
python3 vendor/ffmpeg-skill/scripts/cut.py in.mp4 --segments 0-12.4,31-47.8 --accurate -o baseline.mp4
```

A lossless (`-c copy`) cut can start on an earlier keyframe; it is safe only on a keyframe or for a rough look.

## J-cut and L-cut with the ffmpeg-skill

```sh
# J-cut: the next clip's sound starts 0.5 s before its picture (each boundary costs 0.5 s of handle)
python3 vendor/ffmpeg-skill/scripts/join.py a.mp4 b.mp4 --transition none --audio-lead 0.5 -o j.mp4
# L-cut: the last clip's sound runs 0.5 s into the next picture
python3 vendor/ffmpeg-skill/scripts/join.py a.mp4 b.mp4 --transition none --audio-lag 0.5 -o l.mp4
```

## J-cut with plain ffmpeg (handles from your clips)

Picture: A from 0 to 5 s, then B from its 2.0 s mark. Sound: A's own audio, plus B's audio starting 0.5 s early, that is from B's 1.5 s mark placed at timeline 4.5 s. Sync is kept because B's audio is taken from the same source time as its picture.

```sh
ffmpeg -i A.mp4 -i B.mp4 -filter_complex "
[0:v]trim=0:5,setpts=PTS-STARTPTS[va];
[1:v]trim=2:7,setpts=PTS-STARTPTS[vb];
[va][vb]concat=n=2:v=1:a=0[v];
[0:a]atrim=0:5,asetpts=PTS-STARTPTS[aa];
[1:a]atrim=1.5:7,asetpts=PTS-STARTPTS,afade=t=in:d=0.1,adelay=4500:all=1[ab];
[aa][ab]amix=inputs=2:duration=longest:normalize=0[a]" \
-map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac j.mp4
```

`adelay` is in milliseconds (4500 = 4.5 s). For an L-cut swap roles: keep A's audio 0.5 s longer (`atrim=0:5.5`) and start B's audio at 5.0 s. `amix normalize=0` keeps levels unchanged (FFmpeg 4.4 or newer).

## B-roll cutaway over the A-roll

```sh
python3 vendor/ffmpeg-skill/scripts/broll.py talk.mp4 --insert product.mp4 --at 12 --end 16 --audio a -o talk_broll.mp4
```

The A-roll timeline and length are unchanged; `--audio b` replaces the sound inside the window, `--audio mix` blends it.

## Jump cut with framing alternation

Even-numbered pieces get a 107.5% crop so the jump reads as a camera change; odd pieces stay at 100%.

Crop back to the original frame size (replace `1920:1080` with your frame size):

```sh
ffmpeg -i piece2.mp4 -vf "scale=trunc(iw*1.075/2)*2:trunc(ih*1.075/2)*2,crop=1920:1080" -c:a copy piece2_zoom.mp4
```

For a punch-in use `1.15`. Split the piece at the first word of the punchline and again after its last word so the zoom does not run on.

## Flash at a block change (2 frames)

```sh
# white flash over 2 frames at 30 fps starting at 2.0 s; then check that luma does not stay washed out
ffmpeg -i in.mp4 -vf "fade=t=in:st=2:d=0.0667:color=white" out.mp4
```

Flashes belong at block changes only; the flash frame must not hold above mean luma 205 for more than a couple of frames.

## Smash cut

No recipe beyond a hard cut: cut the picture and the sound together to the opposite texture (loud to silent, silent to loud), no fade, no whoosh.

## Whip pan

Two shots with motion blur in the same direction. In code-driven animation draw the blur as one smeared frame pair, not seven stepped copies (a seven-copy whip at 22% opacity read as ghost eyes). For filmed footage, cut on the peak of the blur in both shots.

## Cut to the beat

```sh
python3 vendor/ffmpeg-skill/scripts/scenes.py music.wav --beats --json > beats.json
python3 vendor/ffmpeg-skill/scripts/cut.py in.mp4 --segments 0-12,12-30 --snap beats --snap-source beats.json -o beat.mp4
```

A detected tempo can be half or double the felt tempo, and a beat is a candidate, not an order: confirm by listening and keep cuts tied to the meaning of the words.

## Sound match

Find the moment each sound peaks and align that point on the cut (`earshot make` reports `peak at`). To put a sound's peak on frame `t`, start the file at `t - peak_s`.
