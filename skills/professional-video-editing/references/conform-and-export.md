# Conform and export

Last mile: relink, assemble, encode, check. Platform numbers come from the pinned tools' export tables and this project's delivery checklist; upload limits change, so check the destination's current limit. Tags: **Applied** (delivery checklist used on real pieces), **Upstream** (tool documentation).

## 1. Conform checklist

1. Relink all media to the full-resolution originals. Confirm there are no offline frames and no proxy in the timeline.
2. Verify the timeline spec: resolution, frame rate, color space, audio layout (see [ingest](ingest-and-sync.md)).
3. If a title, caption or graphic was built for one aspect ratio, rebuild it for the other. A vertical version is its own composition with its own framing, text zones, opening and call to action, not a crop of the horizontal master (a 16:9 to 9:16 crop throws away about 70% of the width).
4. Freeze the timing. Any later change goes through a new version and `invalidation_plan.py`.

## 2. Targets by destination

| Destination | Frame and codec | Audio | Notes |
| --- | --- | --- | --- |
| Short vertical (Reels, TikTok, Shorts) | 1080x1920, H.264 `yuv420p`, CRF about 20, bt709 tags, `+faststart` | AAC 128 to 192 kbps, 44.1 or 48 kHz stereo, about -14 LUFS, true peak at or below -1.5 dBTP | Keep text out of the bottom fifth, right column and top eighth; check `look.py --safe` |
| YouTube long-form | 1920x1080 (or 4K), H.264 CRF about 18, High profile | AAC 192 kbps (320 kbps in a DaVinci Resolve preset), 48 kHz, -14 LUFS | Resolve: "Restrict to 50,000 kb/s" for 4K-class frames (about 4.2 GB per 11 minutes, 40,000 also fine; H.265 at about 30,000 for about 2.5 GB). "Automatic quality" with H.264 produced 25 GB for 11 minutes |
| Podcast video, broadcast | per spec | -16 LUFS (podcast), -23 LUFS EBU R128 (broadcast) | `check.py --platform podcast|broadcast` |
| Editing master | ProRes 422 HQ or DNxHR HQ `.mov`, PCM audio | PCM | `export.py --preset prores` keeps source colors |

Delivery checklist used on real pieces (**Applied**): vertical is 1080x1920 native composition; long-form 1920x1080; H.264 `yuv420p`; AAC 192k; `+faststart`; bt709 tags. Measure with `loudnorm=print_format=summary` and aim at integrated -14 LUFS with true peak at or below -1.5 dBTP.

## 3. Commands

```sh
# one platform export (scales and pads, constrains duration, sets bt709, picks codec and bitrate)
python3 vendor/ffmpeg-skill/scripts/export.py final.mp4 --preset youtube
python3 vendor/ffmpeg-skill/scripts/export.py final.mp4 --preset reels --fit crop
# loudness: measure only, or two-pass normalize (video stream copied)
python3 vendor/ffmpeg-skill/scripts/loudness.py final.mp4 --measure-only
python3 vendor/ffmpeg-skill/scripts/loudness.py final.mp4 -I -14 --tp -1.5 -o final_norm.mp4
# platform conformance (PASS/WARN/FAIL table; exit 1 on FAIL), plus black/frozen/silence content rows
python3 vendor/ffmpeg-skill/scripts/check.py final_norm.mp4 --platform reels --content
# what changed between two versions (expect only 12 to 18 s to differ)
python3 vendor/ffmpeg-skill/scripts/check.py new.mp4 --compare old.mp4 --expect-changed 12-18
# open in an NLE or hand over a timeline
python3 vendor/ffmpeg-skill/scripts/render.py project.json --export-timeline edit.fcpxml
```

Plain ffmpeg equivalent of a social master, for when you do not use the scripts:

```sh
ffmpeg -i locked.mov -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart master.mp4
```

Deliver the loudness in the audio, not in the picture pass: normalize the audio with a two-pass `loudnorm` or your mix, then mux. Measure the **exported file** afterwards, not the session.

## 4. Platform safe zones

TikTok, Reels and Shorts cover the bottom fifth, the right column and the top eighth with their own interface. Keep text and faces out, and shade the zones during review: `python3 vendor/ffmpeg-skill/scripts/look.py reel.mp4 --safe tiktok --at 3`.

## 5. Package (`export/`)

| File | Notes |
| --- | --- |
| `<id>.mp4` | master |
| `<id>-cover.jpg` | cover, always attached when uploading |
| `<id>.srt` | burned-in captions are separate; ship the SRT |
| `copy.md` | per-platform caption, call to action, hashtags |
| `CREDITS.md` | every real clip, image and music with source and license |
| `review/` | decision log, review record, QA evidence, skills and tool versions |
| optional `edit.fcpxml` / project | when the next editor needs the timeline |

Name the version and the hash of the master in the review record.

## 6. Updating a delivered file

For one fix, patch rather than re-render everything when parameters and keyframes allow: replace only the audio stream if the picture is unchanged; for a localized visual defect re-render only the affected GOP window from a base without the defect and copy the rest. Never join pieces with different codecs, resolution or frame rate by stream copy, and check every join: frame count, timestamps, audio clock and that the copied suffix is identical. One recorded case: five effect windows needed 25.833 s of GOP re-encoded in 170.16 s with the rest copied (an effective strategy, not a promised time), and a transport-stream join came out 67 ms early until explicit durations were set. **Proven** (recorded incident). See [audiovisual-production](../../audiovisual-production/SKILL.md).

## 7. Review before sending

Watch the export at 1x with sound, then muted at phone size; run `check.py --platform`, `edit_review.py report`, `edit_review.py strip` on every cut that changed; compare cover, SRT and credits with the final version of the video.
