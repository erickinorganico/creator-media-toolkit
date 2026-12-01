# Cover and assembly: B-roll, layouts, hooks, titles

How to dress a dialogue edit once it is cut. Tags: **Upstream** (pinned kit's own measurements), **Applied** (used on real pieces, approval not recorded), **Experimental**.

## 1. B-roll: find it, look at it, place it

Tools: [`broll.py`](../../../vendor/ffmpeg-skill/scripts/broll.py), [`join.py`](../../../vendor/ffmpeg-skill/scripts/join.py), [broll](../../../vendor/video-editor-skills/skills/broll/SKILL.md), [motion-broll](../../../vendor/barty-motion-graphics/skills/motion-broll/SKILL.md).

1. **Spot it.** A clip with zero words is B-roll. A clip whose "words" are song lyrics or another language (radio, a cafe) is B-roll too. If all clips were recorded in sequence, keep recorded order: B-roll sits where it was shot. A transcript-only cut silently drops every clip without words; do not.
2. **Watch it.** Five frames per clip led to bad cuts. Make a contact sheet at 2 frames per second (about 8 per row, small) for each B-roll clip and read what is said right before and after it. Ask: what is the action, where does it start and resolve; is there a natural transition (a camera going into a bag, next clip coming out of black: cutting black to black is a free transition, fixed-length cutting destroys it); which part is steady and framed; is it vertical (it will crop to the middle in a horizontal frame, flag it).
3. **Length follows the action.** Quick cutaway 2 to 4 s; a transition sequence 6 to 8 s; an outro over a drive 10 to 15 s; a soft-focus shot gets the shortest slot. Inserts that explain a detail: 0.6 to 1.5 s with the detail legible.
4. **Place by meaning.** One visual per noun phrase; each item of a spoken list gets its own shot. The B-roll shows what is being said at that instant.
5. **Cutaway command**: `python3 vendor/ffmpeg-skill/scripts/broll.py talk.mp4 --insert product.mp4 --at 12 --end 16 --audio a` keeps the A-roll audio and timeline (`--audio b` replaces, `--audio mix` blends; repeat `--insert/--at` for several).
6. **Natural sound.** After loudness normalization a silent B-roll clip can be boosted by about +30 dB into pure hiss: set it back to 0 dB. A clip with music or radio in it fights the music bed: pull it down about 8 dB. The B-roll's own sound is real and often better than library effects.
7. **Preference order for explainer B-roll (short-form kit)**: real footage of the thing named; a real screen recording zoomed into the part being talked about with a visible cursor; an animated UI mock labeled as an example; AI video with concrete metaphors; short (under 1 s) highlight crops of a real page. Never invent numbers, results or a successful test. Use each B-roll scene once per reel (another crop, speed or grade is not a new scene). Small UI floating in empty space is the fastest "AI edit" tell: zoom it to fill the panel. A whole web page shrunk to phone size is unreadable: crop to the phrase and highlight it on the spoken word. Never click "Accept" on cookie dialogs while recording. **Upstream.**
8. Do not play a narrator's voice over footage of a real person talking: viewers will think that person is speaking in that voice. **Upstream.**
9. Motion graphics B-roll timed to words ([motion-broll](../../../vendor/barty-motion-graphics/skills/motion-broll/SKILL.md)): decide per clip whether it is a full-frame cutaway (3 to 10 s, never in the first second of the hook or on personal or emotional lines, at least about 2 s of face between cutaways) or a panel in empty space (a picture-in-picture or split already leaves room). Never invent numbers; show relative bars or labels taken from the transcript. **Upstream.**

## 2. Layouts for vertical talking-head shorts (1080x1920)

Measured on 27 top short-form reels by the upstream kit; use as a starting point for your own style. **Upstream.**

| Layout | Geometry | Share of the reel |
| --- | --- | --- |
| Split | B-roll on top (y 0 to 880), speaker below | 30 to 42% |
| Full B-roll | footage fills the frame | 50 to 55% |
| Punch-in | tight shot of the speaker for pivots, emphasis and the call to action | 5 to 15% |

Every change is a hard cut. The speaker is on screen about 45% of the time and never gone more than about 3.5 s. The first frame is a split with the topic's tool or brand on top. Average shot 1.1 to 1.4 s, none over about 2.8 s; first cut at 0.6 to 1.0 s.

Story order: hook in the first 3 s (a claim or command that names the tool or person); one line of credibility; if there is a list, show all items early, blurred, as an open loop; for each item a section card, a one-line definition, two or three literal visuals and a punch-in on the key line; a resolution that calls back to the hook visual; a call to action that shows the resource first, then a punch-in with the comment keyword. Never assemble a call to action the speaker did not say.

Variants: **raw reel** (lighter): no B-roll, no music, cut only retakes, stutters and dead air; one word on screen at a time, small, lower middle. **Short from a long video**: screen recording on top, face cam below, word-highlight captions on the seam, value in the first 3 s, proofs in the long video's order, end on a complete takeaway, keep labels below the top 130 px.

### Split screen with an avatar or presenter on top (Applied, approval pending)

A top zone of 1080x760 for the presenter and material below, with 1 to 3 word captions in a heavy sans over the line separating the zones. Set the presenter's vertical offset so the frame runs from the top of the head to the chest (one avatar needed an offset of about 200 px). When the presenter speaks, the bottom half carries B-roll or motion graphics; at the end the bottom half dims so a call-to-action capsule (dark translucent, thin accent border, accent "follow" button) has room. A rule one creator fixed after review: no emoji inside the video (titles, call-to-action); emoji stay in the post copy only.

## 3. Assembling a hook clip and a host take

Pattern used in a scripted pipeline (**Applied**): hook clip plus host clip into one vertical draft.

1. Probe both clips; if a clip has no audio, add silent stereo (`-f lavfi -i anullsrc=channel_layout=stereo:sample_rate=44100`) so the concat has matching streams.
2. Encode each segment with identical parameters: scale to fit inside 1080x1920, pad to full frame with your background color, `setsar=1`, one fixed fps, `-pix_fmt yuv420p`, H.264 (`-preset veryfast -crf 21`), AAC stereo 44.1 kHz at 128k, `-movflags +faststart`. Limit each segment's length.
3. Concat with `-f concat -safe 0 -i list.txt -c copy`. Stream copy works because every segment now has identical parameters.
4. Overlay identity (a handle capsule) in a transparent PNG drawn once at the delivery size. Mark the output as a DRAFT with a banner until rights and approval of the avatar or clips are confirmed, and keep the flag out of the final.
5. This is safe because there is no lip-sync continuity across the join. Joins inside a continuous talking take must be cut from exact frame numbers in one pass (see [dialogue edit](dialogue-edit.md)).

A related prep step: produce a first pass of silence candidates (`silencedetect=noise=-25dB:d=0.3`) as proposals for a human; the decision comes from word timing.

## 4. Titles: only in the hook

One creator's fixed rule, applied to six delivered drafts, approval pending (**Applied**): the title lives only in the hook, from the first frame to the end of the first host shot (about 3.25 to 4.4 s in those pieces), then it flickers and goes off in 0.4 s together with its scrim. Treat the length as a parameter (your "hook length").

A neon title behind the speaker (**Experimental**, one batch):

- Two lines: a small tracked line and a giant word in a black-weight sans, uppercase, bright core with a colored glow in about 4 layers.
- Tube-neon turn-on: each letter flickers 2 to 3 times with a fixed seed over 0.1 to 0.8 s. Sound: clicks plus a 120 Hz hum.
- Behind the subject: the head covers about 50% of the cap height of the big word. The height comes from the median of the matte's top edge. A descender (the tail of a Q) can be covered by hair, which is why coverage stayed at 50%.
- Matte: crop the top half of the host shots and run a person-segmentation matte (a human-segmentation model, about 1.1 to 1.3 fps on CPU); one matte of the first shot is enough when the title is hook-only.
- Render only the hook segment (about 40 s project time) and overlay it on a base without title with `overlay=eof_action=pass`, then mix.
- Pitfalls: pre-install the ONNX runtime for the matte tool with its CUDA install skipped on CPU-only machines; vendor the animation library locally instead of a CDN; in a shell `while read` loop ffmpeg and node eat stdin, so pass `-nostdin` and `< /dev/null`; do not edit a shell script while it runs; an automated contrast check flags the neon letter against its own glow, a false positive: judge it on a snapshot.

## 5. Captions and text zones

- Phone-safe zone for 1080x1920: x 90 to 930, y 200 to 1600 as a starting rule; keep the right edge and bottom clear of platform UI (`look.py --safe tiktok|reels|shorts` shades the UI zones).
- 1 to 3 words per chunk split on phrase boundaries; hard swap, appearing 2 frames before the first word. One look for the whole reel: every caption in the same dark box with a thin light edge, so it reads on black, white and footage. Never white on light: measure the pixels behind each caption. Heavy sans, uppercase, about 62 to 64 px at 1080 wide (a serif accent on 5 to 20% of chunks, never two in a row; color on 25 to 45% of chunks, whole chunk only). **Upstream.**
- Never over the mouth or chin; a caption that crosses a cut moves to the new shot's spot on the cut frame. On shots that are text to read, move captions to a clear zone instead of letting them disappear.
- Long-form captions: one line, max 42 characters (up to about 50 to avoid a lone last word); new cue at a pause of 0.6 s or more, at a sentence end, or after 3.2 s; 0.9 s minimum on screen; end 0.25 s after the last word; first cue starts at 00:00:00,000; new file name per version. Clean stutters, fillers and self-corrections; check names on the web; read every cue before import. **Upstream.**
- Burn captions after any crop or resize. Text burned small and then upscaled by an export comes out soft: fit to the delivery size first.

## 6. Premium finish checklist for titles and call-to-action

- Title: no box, soft shadow, a dark gradient scrim at the top, a short accent line, fade in over 0.7 s, break into two balanced lines without widow words. **Applied.**
- Call-to-action: show the resource first, then the capsule with the comment keyword; the lower half dims so it breathes.
- Close the promised lesson before the call to action; a request to comment must not be the only answer.
