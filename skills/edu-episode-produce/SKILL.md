---
name: edu-episode-produce
description: "Sound, render, verify and deliver a directed 2D vertical educational episode: a cue sheet with one sound per visible action, peak-aligned to the contact frame and ducked under the voice, one-command production (audit, contact sheet, mix, parallel render by spans, concat and mux, review copy, full decode, audio receipt, comparison with the previous version), a mandatory self-critique on 2 fps contact sheets, versioned delivery with a change log, and metadata cleaning before publishing. Includes portable tools for cues and the audio receipt and commands for captions, loudness and platform checks. Use after direct."
---

# Episode stage 3 of 3: produce and deliver

After [edu-episode-direct](../edu-episode-direct/SKILL.md). Everything happens inside the new `production-vN` folder. Orchestrator: [edu-episode-express](../edu-episode-express/SKILL.md).

## When to use / when not

Use once the audit says 0 failures and the shot sheet reads without sound. If a render pass does not fix a visual defect, **the problem is in the shot, not the engine**: go back to direction for that shot.

## Inputs and tools

- `shots`, `episode` state, `timeline.json`, takes, music, `captions` from the earlier stages.
- This repo: `tools/edu-episode/place_cues.py` (cue sheet to stereo track with peak alignment and ducking), `tools/edu-episode/audio_check.py` (audio receipt on the MP4), `tools/edu-episode/check_shots.py`.
- Sound sources, in order of preference: recorded CC0 effects from [barty sound-effects](../../vendor/barty-motion-graphics/skills/sound-effects/SKILL.md) (`sfx/kit/*.ogg`: whoosh, click, pop, riser, impact, tick; manifest lists licences; run `scripts/sound_pass.py` for a measured sound pass with beat-grid check and `CREDITS.txt`) or effects generated with [earshot](../../vendor/earshot/skills/earshot/SKILL.md) (`earshot make "a soft wooden thud" -o sfx/thud.wav`, or a film kit with `earshot kit init/render/check`). Convert to PCM WAV: `ffmpeg -i x.ogg -ar 48000 x.wav`.
- ffmpeg 6+; [ffmpeg-skill](../../vendor/ffmpeg-skill/SKILL.md) `scripts/check.py --platform reels|tiktok|shorts` for platform compliance and `scripts/caption.py` for burned captions.

## 1. Effects (cue sheet)

Format: one row per cue `effect,t,gain_db,pan` ([templates/edu-episode/cues.csv](../../templates/edu-episode/cues.csv)). The vocabulary used in the source series: `whoosh`, `swish`, `thud`, `tick`, `scratch`, `twinkle`, `blip`, `boing`, `womp`, `warm_on`.

Rules:
1. **One event per visible action**: entrance, hit on the table, question mark, crayon stroke, page, click, light, bounce, scribble. Use the same times as the shot table, with the **peak of the sound on the contact frame** (`place_cues.py` shifts each file so its loudest sample lands on `t`).
2. **No effects over important words.** Duck effects about **3 dB** under the voice (`--voice voice.wav --duck-db 3`). Do not fill every silence: silence before the payoff is a tool.
3. **Voices are never edited or replaced.** The mix uses the same takes, start times and gains as the timeline.
4. Prefer recorded effects. The source engine synthesized some effects locally (marked experimental here); the pinned sound-effects skill forbids sine-beep synthesis for the finished piece.
5. Vary takes within a category so repeats do not sound robotic; log the file and licence of every sound in a credits file.

```bash
python tools/edu-episode/place_cues.py cues.csv --sfx-dir sfx --duration 23.0 \
       --voice audio/voice.wav --duck-db 3 --output audio/sfx_mix.wav
# stems: voice.wav (timeline order), music.wav (with silent spans), sfx_mix.wav
ffmpeg -y -i audio/voice.wav -i audio/music.wav -i audio/sfx_mix.wav \
  -filter_complex "[0:a][1:a][2:a]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-2:LRA=11[a]" \
  -map "[a]" -ar 48000 audio/mix.wav
```
Music: `music_start`, silent spans (the ellipsis), and gain per span come from the episode file; **duck music 8-12 dB under voice**. Keep the stems (`voice.wav` and `rest.wav` = music + effects) for the audio receipt.

## 2. Produce (one command)

A production script should do, in order, and **stop at the first failure**:

1. Per-frame audit (stop on failures).
2. Contact sheet of all shots.
3. Mix (voice + music + effects) and write `mix-cues.json`.
4. Render **in parallel by spans** (frame ranges), PNG or raw pipe, 30 fps:
   ```bash
   # example: 4 spans of an 800-frame episode, each piped to an intermediate with the same codec params
   for s in 0 200 400 600; do
     python render_span.py --start $s --count 200 | ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - \
        -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p part_$s.mp4 &
   done; wait
   printf "file 'part_%s.mp4'\n" 0 200 400 600 > parts.txt
   ffmpeg -y -f concat -safe 0 -i parts.txt -c copy video_only.mp4
   ```
5. Mux: `ffmpeg -y -i video_only.mp4 -i audio/mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart final.mp4` (burn captions only if the platform needs them; see captions).
6. **Review copy** with CRF 24, under 30 MB: `ffmpeg -i final.mp4 -c:v libx264 -crf 24 -preset medium -c:a aac -b:a 128k review.mp4`.
7. **Full decode**: `ffmpeg -v error -i final.mp4 -f null -` (must print nothing).
8. **Audio receipt**: `python tools/edu-episode/audio_check.py final.mp4 --voice audio/voice.wav --rest audio/rest.wav --json evidence/audio.json` (correlation >= 0.99, offset 0, voice 18 dB or more over the rest; reports LUFS and true peak).
9. **Comparison with the previous version**: same-time contact sheets side by side (`hstack`) plus duration/size/LUFS table in `COMPARISON.md`.
10. **Receipt** `evidence/qa.json` with frames rendered/expected, failures, decode result, audio receipt, LUFS, file sizes.

Use the final encode `-preset medium` (the source series moved from `slow` to `medium` to save time with no visible loss). About **15 min with 2 CPUs for 90 s of video**; measured renders were 9-10 min for 2400-2600 frames. Do not run other heavy processes in parallel. Launch in the background (`nohup ... &`) and wait with sleeps under 10 minutes.

**Loudness:** about **-16 LUFS integrated** measured on the exported MP4 (`ffmpeg -nostats -i final.mp4 -af ebur128=peak=true -f null -`); keep true peak below -1 dBTP (the pinned sound-effects skill uses below -4 dBFS for motion-graphics videos). Check mono: `-ac 1`.

**Captions (word-timed):** `build_timeline.py --srt captions.srt --caption-words 3` writes 2-4 word chunks timed to each line. Burn with ffmpeg-skill (`python vendor/ffmpeg-skill/scripts/caption.py final.mp4 --srt captions.srt --platform reels -o final_captions.mp4`; add `--karaoke` for word highlighting when you have word timestamps) or plain ffmpeg `-vf "subtitles=captions.srt:force_style='Fontsize=10,Alignment=2,MarginV=45,Outline=1'"`. Caveat (tested): libass lays an SRT out on a virtual 384x288 canvas, so on a 1080x1920 frame `Fontsize=10` gives roughly 43 px-tall capitals and `MarginV=45` puts the baseline about 300 px above the bottom edge; a pixel-sized value such as `Fontsize=64,MarginV=300` pushes the text off-screen or makes it huge. Check on a phone. Keep captions out of the lower platform UI zone and out of faces.

Platform check before delivery: `python vendor/ffmpeg-skill/scripts/check.py final.mp4 --platform reels` (also `tiktok`, `shorts`).

## 3. Self-critique before delivering (mandatory)

Make contact sheets at 2 fps from the final MP4:
```bash
for s in 0 30 60; do
  ffmpeg -y -ss $s -t 30 -i final.mp4 -vf "fps=2,scale=180:320,tile=12x5" -frames:v 1 sheet_$s.jpg
done
```
Look for: empty air, **dead holds** (identical frames across a long phrase), cut-off labels, horizontal compositions inside a vertical frame, repeated gestures, registration jumps. If found, fix in the shot table, re-run audit and stills, produce again, and **say what you fixed**. You cannot listen: the report says "verified by measurement, human listening pending".

For motion artifacts run [cartoon-motion-stability](../cartoon-motion-stability/SKILL.md) on the gesture windows.

## 4. Delivery

1. Check nobody else is writing in the episode folder (list + modification times) and that `production-vN` does not exist.
2. Copy into `episode-XXX/production-vN/` in batches of 50 or fewer:
   - editables: shot table, episode state and json, captions, cue sheet, and the engine copy;
   - `assets/`, `audio/` (untouched takes, `sfx/`, `mix.wav`, `mix-cues.json`) and `evidence/`;
   - `COMPARISON.md`, the shot sheet, `CHANGES-vN.md`.
   The MP4 is also delivered through the chat or handoff channel.
3. `CHANGES-vN.md`: authorship, what changed and why (with the feedback it addresses), acting per character, camera and editing, verified geometry (numbers from `qa.json`), sound (measurements), honest limits.
4. **Do not publish.** Before publishing run the metadata cleaner and verify: `ffmpeg -i final.mp4 -map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact -c copy clean.mp4` (the bitexact flags stop ffmpeg writing its own `encoder` tag), then `ffprobe -show_format -show_streams clean.mp4 | grep -i -E "tag|encoder|creation"` should list only the structural container brand tags.
5. Final answer, short: what improved, how it was verified, what is missing (human listening, metadata cleaning), files.

| Step | Reference time |
| --- | --- |
| Prepare | 10-15 min |
| Direct | 30-60 min with the 1-minute audit loop |
| Produce | about 15 min |
| Deliver | about 5 min |

## Review criteria

| Check | Pass when |
| --- | --- |
| Audit | 0 failures before render; all frames rendered N/N |
| Decode | full decode prints no errors |
| Audio receipt | correlation >= 0.99; offset within 1 ms; voice >= 18 dB above rest; about -16 LUFS; no clipping |
| Cues | every visible action has one cue; none over an important word; peak on the contact frame (inspect a waveform around 5 cues) |
| Sheets | no dead holds, no cut-off labels, no horizontal layouts in a vertical frame |
| Versions | previous version untouched; comparison written |
| Report | says "human listening pending" |

## Proven vs experimental

- **Proven in production:** the one-command pipeline with audit-first and per-stage stop; parallel render by spans; review copy under 30 MB; the full decode; the audio receipt; the self-critique on contact sheets (it caught empty crayon areas on one episode and led to a re-render); versioned delivery; `music_end` as a parameter after a hard-coded end broke the mix; medium preset.
- **Experimental:** locally synthesized effects (the named vocabulary); using the pinned recorded-SFX library in this pipeline (suggested, not run in the source series); portable stand-ins `place_cues.py` and `audio_check.py` (tested only on synthetic audio here); caption burning with ffmpeg-skill (not run here).
- **Not verified:** that the cue density is optimal for retention.

## Worked example (invented)

23.0 s episode, 14 shots, 31 cues. `place_cues.py` places `thud` at 0.00, `whoosh` at 1.55... with `--voice` ducking 3 dB. Produce takes 11 min; `audio_check.py` -> correlation 0.9993, offset 0.0 ms, voice margin 21.4 dB, -16.2 LUFS. Contact sheet at 0-30 s shows the crayon scene from 9 to 13 s empty in its lower third; enlarge the drawing, re-audit, re-render once. `CHANGES-v1.md` says "verified by measurement, human listening pending".
