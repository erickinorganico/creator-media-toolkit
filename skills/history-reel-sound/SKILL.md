---
name: history-reel-sound
description: Use this for the ElevenLabs voice-over (one take), word-synced subtitles, voice-ducked music and foley of a history-channel-style reel.
---

# Voice + subtitles + music + foley

## 1. Voice (ElevenLabs, without duplicating credits)
Follow elevenlabs-voice: check revision/voz-elevenlabs.json and voz-lock.json, take the lock, generate ONE take.
- Proven voice: Carlos Garza - Mexican Narrator (HS7W0ly7cmPolP5WMyz9), eleven_v4, generations_count 1.
- Prompt with [documentary narrator, intrigued, measured] at the start and [suspenseful] before the climax; years written out in words.
- The content_url from storage.googleapis.com is downloaded with curl from the cloud.
- Per-word timings: creative_add_flow_asset_node(generation_id) -> creative_transcribe_audio (scribe_v1, 0 credits). Save revision/voz-palabras.json without the [..] tags. Write the manifest and release the lock.
- 25 s ≈ 385 credits.

## 2. Subtitles
comp/words.json = [[text, start, end]] with the voice offset (e.g. +0.25 s). WD[i].show changes what is displayed ("1904.").
REEL.caption(ctx, t, WD, {x, y, lines:[{from,to,size}], align}): petrol-blue box, Playfair Display italic condensed to 78 %, word by word (2 draws), larger emphasis line; one group per phrase; inside the camera; never over faces.

## 3. Mix (scripts/reel_mix.py mix.json mix.wav)
- Bed by chord sections + piano-like pulses + optional kick on the escalation.
- Ducking by voice envelope: duck_db -9, attack 30 ms, release 350 ms.
- stillness: music at 18 % before the climax.
- Foley: whoosh on each tilt (pre .22), slam on paper, creak + thump on falls, stepclick on counters, tick on clock, flash_crack + boom on glitch, flutter on cards, scribble on markers, a sound on every hard cut.
- scripts/mux.sh video.mp4 mix.wav final.mp4 -> -14 LUFS, limiter, ~8 Mbps.

## 4. Verification
analyze_audio.py: voice band 0.35-0.55 (refs 0.34-0.55), bass < 0.3, onsets 1.3-1.9/s, cuts with sound >= 70 %. ebur128: ≈ -14 LUFS, peak <= -1 dBTP.
