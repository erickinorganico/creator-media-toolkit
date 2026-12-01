---
name: audio-workflow
description: "Mix and finish speech, music, and sound effects for creator videos. Use for dialogue cleanup, continuity, room tone, ducking, foley, loudness, peak checks, and delivering stems."
---

# Audio Workflow

1. Build separate dialogue, ambience, music, and effects tracks. Sync the original recordings and spot-check sync at both ends. Keep original audio available so cleanup can be revised.
2. Fix clip gain and obvious noise first. Use light cleanup and restore room tone between cuts. Listen for pumping, gated tails, phase problems, harsh esses, and clipped consonants.
3. Set dialogue intelligibility as the reference level. Ride or duck music under dense words. Pick effects by scene action, trim their attack against the event, and leave space before important reveals.
4. Check the loudest passage and quietest dialogue on headphones and a small speaker. Measure the full exported file and use the brief or distributor specification for loudness and true peak.
5. Keep an editable mix and export the final stereo track. Supply stems when requested, and record the sample rate, channel layout, and which version they match.

Example analysis command for an exported master:

```sh
ffmpeg -hide_banner -i master.mp4 -vn -af ebur128=peak=true -f null -
```

Review the meter summary together with listening notes. Recheck the rendered file after replacing captions, retiming picture, or changing its audio track.
