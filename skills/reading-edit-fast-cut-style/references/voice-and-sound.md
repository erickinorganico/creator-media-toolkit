# Voice as the clock, and sound for fast-cut readings

## Voice
1. **One take per piece**, plus a separate short take for the title (so the video can start with speech in the first second). Never retry blindly: every generation spends the owner's budget. Lock the take with a manifest (text, voice, model, speed, hash).
2. **Word timings** from local ASR (faster-whisper `small`, no initial prompt: a script prompt made it skip half of a take). Your TTS provider may not return timings.
3. **Match speed.** The voice read faster than the silent montage (25.9 s of voice against 36 s of on-screen text on the pilot). Do not stretch the voice. Slow it slightly where it fits (0.88-1.0, the slowest that fits) and open the pauses at punctuation: comma 0.30 s, semicolon 0.42 s, full stop 0.62 s.
4. **Re-time the video phrase by phrase** so every phrase starts on screen when the voice starts it. Cap the speed-up at 1.5x per phrase; if more would be needed, open the pause after that phrase instead. The title section stretches until the spoken title fits; the passage starts 0.3 s after it. Where a clip was slowed to 0.6-0.8x real footage can look jerky: check those spans (three in one piece).
5. **Rebuild the sound** on the new timeline from the marks; never time-stretch music.
6. **Result on the batch:** pieces got shorter when the voice was faster than the montage (40.3 -> 35.8 s; 53.6 -> 45.1 s) and longer when slower (35.6 -> 38.1 s).
7. **Sync check:** a sheet with one frame 0.2 s after every phrase start; the first word of the phrase must already be on screen.

## Sound effects (recorded, not synthesised)
Soft synthesised clicks and pops were rejected. Use recorded samples under a free sound-effects licence (Mixkit's licence is one; keep the licence text in the credits folder), and keep effects present through the whole piece:

| Moment | Effect | Level |
| --- | --- | --- |
| Opening | tape rewind, then a deep hit on the title word | hits -5 to -9 dB |
| Every scene entry | whoosh | -11 dB |
| Section start | short impact | -5 to -9 dB |
| Each match-cut image | camera shutter | -13 dB |
| Each word | soft typewriter key, low, at least 0.11 s apart | -22 dB |
| Emphasised word | heartbeat-style impact | -5 to -9 dB |
| Each heavy damage hit | static or glitch burst (gated, high-passed noise, 0.2 s) | -7 dB |
| Into the last word | riser, then a trailer hit on the word | peak near -6 dBFS |

Process: trim each sample to its attack, align its peak to the cut (the peak lands one frame after its image), normalise, then set the level per category. The music bed ducks under the voice; effects do not.

## Loudness
- Silent-voice version: the whole mix is a bed for a voice to come, -21 to -19 LUFS (measured -19.7 to -21.0 across the batch). Beds from different sources differed by 6 dB or more: level each bed to a fixed target (about -23.8 LUFS) before applying the bed gain, then measure.
- With voice: about -14 LUFS integrated; true peak below -1 dBTP (the batch had -0.7 to -1.1 dBTP with voice and -2.2 to -5.8 dBTP without).
- Add a limiter on the final mix (`alimiter=limit=0.7`: peaks about -3 dBFS) whatever the bed.
- Nobody has listened to these mixes in this workflow: pronunciation of unusual names and the volume of effects need a human ear.
