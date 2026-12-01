# The 6 to 12 s cover piece (Short, Reel, TikTok) with the cover character

Covers the content of a short hook piece in which the thumbnail "comes alive". The approved reference was 7.5 s, 1080x1920, 30 fps, with sound and a loop. Same rig, same QA.

## Structure that hooks

| Segment | What happens | In the sample |
| --- | --- | --- |
| Frame 0 | The complete cover: readable title and the character already in frame and moving | Title with a bounce, he walks in with a bucket |
| 0 to 2 s | One clear intention and one expectation | Sets the bucket, one drop falls |
| about 2.5 s | A pause: look to camera, silence | "I knew it" face |
| about 3 s | The "what if it did?": surprise with everything (impact, zoom, sound, text) | The jet starts, "WATER?!" |
| 4 to 5 s | Brief enjoyment | Smiles at camera |
| about 5 s | Second twist: reality returns | The water cuts out |
| End | A dry punchline with a label and a hard cut to the start | "Lasted 2 seconds." |

Rules: the character is visible in the first frame (start the internal clock ahead); two twists, not one (the second pays the title's question); the last frame cuts cleanly into the first (no fade, no end card); it must work without sound (the point is in the picture and one or two labels); real figures and facts verified.

## On-screen text

- Title at the top in a heavy display face, dark, the key word in the accent and larger; it fills the top third and does not move.
- At most two more labels: a reaction label (accent fill with paper border, enters with a bounce, tilted) and the punchline (paper box with a dark border and an accent shadow, at the bottom).
- Each label stays at least 0.9 s; none covers the face or the title.
- The account name small at the bottom. Keep the lower 250 px and the right strip free for the app's interface.

## Camera and effects

- A slow constant push (1.00 to 1.045) so there is never a still frame.
- At the twist: 2 impact frames (accent background with white rays), a shake that dies in 0.35 s, a punch-in with overshoot to 1.17.
- At the punchline: a dry zoom to the face (1.32), then slow drift until the cut.
- Parallax layers: clouds 0.15, hills 0.3, houses 0.6, action 1.0, foreground 1.2; something alive in the background that tells the same story (the water tower that empties).
- Fixed grain at 7 percent and a soft vignette near the end. Mean luma under 205.
- The ideal background is an engraving-style illustration in greys with parallax; a coded background is plan B (see `living-backgrounds-code`).

## Sound

Procedural effects with numpy (zero cost), one per visible action: footsteps on each footfall, a metallic hit when the object lands, a drop, a rattle before the twist, a low hit and the jet at the twist, a boing on the jump, a squeal at the cut-out, a low hit on the punchline. A very quiet ambience bed so there is no digital silence. Times come from the same constants as the animation: if you move a beat, move its effect. Mix at -14 LUFS, true peak at or below -1: `ffmpeg -i silent.mp4 -i sfx.wav -af "loudnorm=I=-14:TP=-2:LRA=11" -c:v copy -c:a aac -b:a 192k -shortest final.mp4`. If it carries a voice, one take and the effects 8 dB under the voice.

## Flow

1. Topic and title (`what-if-video-titles`, `video-hook`); write the beat table with seconds.
2. Copy the kit into a new folder `<slug>-vN-<date>`; change the scene and the timeline.
3. `python render.py silent.mp4` (about 1.5 min for 7.5 s on two cores).
4. `python qa.py silent.mp4`: 0 freezes, no wash-outs, every jump confirmed intentional.
5. Contact sheet and close crops of every new pose; fix the cause in code and repeat 3 to 4.
6. `python audio.py sfx.wav` and mix with ffmpeg; measure LUFS and peak.
7. Deliver the MP4 with the beat table and what remains open. Do not publish. Keep earlier versions for comparison.
