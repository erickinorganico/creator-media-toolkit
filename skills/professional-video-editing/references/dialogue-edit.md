# Dialogue edit: transcript-driven cutting

Goal: remove retakes, false starts, dead air and distractions while the speaker still sounds like a person. The danger of a transcript cut is that it is too precise: every cut becomes a jump cut and the video "pops". Numbers below come from pinned third-party tools that documented them from real edits (tag **Upstream**) unless stated.

Tools: [cut-silences](../../../vendor/hyperframes-student-kit/.agents/skills/cut-silences/SKILL.md), [cut-mistakes](../../../vendor/hyperframes-student-kit/.agents/skills/cut-mistakes/SKILL.md), [rough-cut](../../../vendor/video-editor-skills/skills/rough-cut/SKILL.md), [vlog-pacing](../../../vendor/video-editor-skills/skills/vlog-pacing/SKILL.md), and [`silence.py`](../../../vendor/ffmpeg-skill/scripts/silence.py) / [`cut.py`](../../../vendor/ffmpeg-skill/scripts/cut.py) from ffmpeg-skill.

## 1. Transcript first, volume second

Cut from word timestamps and use the waveform only to refine edges. A volume-only `silencedetect` pass over a 34-minute class produced about 800 choppy pieces; cutting from word timestamps produced about 120 pieces the creator accepted. You still need the waveform: an untranscribed sound (breath, laugh, object) is not a pause.

## 2. Pass 1: assembly and retakes

1. Read every word of every clip in order, as a story, before deciding anything.
2. Keep the best complete take of each line, usually the last. Never keep a take that trails off. Cut the restart cue with the botched take ("let me do that again", a swear at themselves).
3. Join two takes only where both sides are silent. If the takes run together, play one take whole.
4. False starts: cut the abandoned sentence plus its restart cue.
5. Spoken notes to the editor ("roll the video here"): cut the words, drop a marker on the join.
6. Keep recorded order unless the brief asks otherwise.
7. Unsure? Keep it and flag it. A wrong cut is invisible to the speaker, a flagged keep is a five-second decision. Typical flags: near-identical lines in a row (emphasis or retake?), self-corrections, a joke about starting three times.
8. A very clean delivery may yield almost no real cuts. Do not cut natural speech to hit a quota.

Write each decision into the [decision log](../../../templates/edit-decision-log.csv): source, in, out, kind, reason, flag.

### Review-gated mistake removal

Candidates (stutter, immediate word repeat, near-duplicate retake, abandoned phrase) are mechanical; whether they are mistakes is judgment. Emphatic repetition ("never, never") and rhetorical doubling look identical to a stutter. Present each candidate with context, collect approvals, then render only the approved cuts. Zero candidates in the report does not mean there are no retakes: read the full transcript anyway.

Hard joins between two spoken words are usually clean for stutters and false starts; for tighter audio add a 20 to 30 ms fade at the join.

## 3. Pass 2: silence and pause shortening

Detect silence by word gaps, then decide per pause.

| Setting | Class / tutorial | Vlog / conversational | Talking-head short |
| --- | --- | --- | --- |
| Trigger: shorten pauses longer than | 0.5 s | 1.0 s | 0.55 s (cut-silences default) to about 0.2 s (tight reel) |
| Keep after shortening | 0.3 s | 0.6 s | 0.14 to 0.24 s |
| Feel | tight | breathing room; 0.5/0.3 felt "popping" | punchy |

Kept breath in `cut-silences`, scaled by context: 0.24 s for pauses of 2 s or more, 0.20 s after a sentence end, 0.14 s otherwise, biased slightly toward the end of the previous phrase. Leftover air in `vlog-pacing` is split 40% before and 60% after the cut. A typical raw take loses roughly 15 to 20% to pure silence at the 0.55 s default. Lower the trigger for a punchier cut, raise it to keep breathing room.

Head and tail of a clip: keep about 0.22 s before the first word and 0.34 s after the last (cut-silences defaults). For a scene inside a longer edit leave more: 0.5 s before the first word and 0.6 s after the last, limited only by spoken words (a lighter click or ambience may stay). Look at the frames first and stop before the speaker reaches for the camera.

Word edges: start = word start minus 0.08 s, end = word end plus 0.12 s, refined to the nearest silence edge within 0.25 s (start) and 0.3 s (end), so soft consonants are not clipped. Transcripts often end words 40 to 80 ms before the consonant has decayed: cut only after a word has fully decayed.

Silence detection thresholds for the waveform check: ffmpeg-skill defaults to -35 dB with a 0.6 s minimum and 0.2 s margin (use -40 to -45 dB in quiet rooms); `vlog-pacing` used -43 dB for 0.25 s. At least 85% of a gap should be silent on the waveform before you call it a pause. A detection list used only to propose candidates (for example `silencedetect=noise=-25dB:d=0.3`, a loose list for a human to confirm against word times) is fine; the decision comes from the words. **Applied** for the loose candidate list.

ffmpeg-skill recipes:

```sh
# list what would be cut, change nothing
python3 vendor/ffmpeg-skill/scripts/silence.py talk.mp4 --list
# word-aware pauses: shorter trigger inside a sentence, longer tail after one
python3 vendor/ffmpeg-skill/scripts/silence.py talk.mp4 --words talk.json \
  --min-silence 0.2 --sentence-min-silence 0.3 --sentence-margin-tail 0.3 --edl keep.txt --timemap timemap.csv
# keep breaths inside sentences, cut only at sentence-boundary pauses
python3 vendor/ffmpeg-skill/scripts/silence.py talk.mp4 --speech-aware
# hear every join before accepting
python3 vendor/ffmpeg-skill/scripts/silence.py talk.mp4 --audition review/joins --audition-seconds 2 --list
```

`--timemap` writes the source-to-output time map. Use it to re-time captions and to find a removed sentence again. A built-in `--profile youtube-talk`, `sns-short` or `podcast-natural` pacing profile exists; `--extract-profile` can measure one from a reference video you like.

`cut-silences` (Node, transcript-driven, deterministic): `node .agents/skills/cut-silences/scripts/cut-silences.mjs transcript.json --video raw.mp4 --out-dir assets --gap 0.55 --head-pad 0.22 --tail-pad 0.34 --apply`. It writes an edit list, a re-timed transcript and a decisions file; its transcript is already on the edited timeline for the next step.

## 4. Fillers

- Vlog or class: fillers stay. It is the speaker's voice. Cut one only when it is clearly dead air on its own. Stumbles inside a word stay (cutting them leaves a visible jump).
- Tight short: a filler can go only when there is silence on both sides. "First, what it does is it transcribes": cutting "what it does is" clipped "First", and putting a pause there made the clipped word sound muted. The version that worked had fewer cuts, all between phrases, and ran about 5 s longer. **Upstream.**
- Never speed the voice up to fit a time.
- `silence.py --filler --words words.json` removes fillers only where a speech engine timed them; discourse markers such as "like" are opt-in (`--filler-extra`) because they carry sentences.

## 5. Keep the speaker

Keep asides, jokes, a laugh, a deliberate pause before a point. Give whole thoughts as one range and let the pacing pass shorten pauses; do not hand-cut pauses.

## 6. Make it feel less like jump cuts

- Every jump cut inside one scene alternates 100% and 107.5% framing so it reads as a camera change. A new scene (new clip, or after B-roll) always opens at 100%; toggling zoom on scene changes adds pops. B-roll is always 100%.
- Punch-in 115% only for the punchline itself (a conclusion, payoff or strong opinion, about one every 2 to 3 minutes in a long piece). Split the piece at the line's first word and again right after its last word; without the second split one punch-in held 83 seconds.
- "It's choppy": measure first how many cuts come from pause shortening, scene edges or zoom, then fix the actual cause (loosen pauses, add scene room, stop zooming on scene changes).
- Add B-roll or an insert over a join instead of hiding it with an effect (see [cover and assembly](cover-and-assembly.md)).

## 7. Revisions

Speakers and clients revise in timeline times ("cut 02:14 to 02:20"). Map them to words with the review file (the transcript with cut words struck through plus a timeline list), edit the keep list, re-plan, rebuild as a new version, report only what changed.

## 8. After the cut

1. Re-transcribe the cut or derive the re-timed transcript from the edit list; check it against the actual video, not the old one.
2. Cut the audio and picture in one pass from exact frame numbers. Encoding each segment separately and concatenating drifted lip sync by about a frame at roughly half the joins. `silence.py` and `cut.py --segments --accurate` cut both streams on one frame grid. **Upstream.**
3. Listen to the joins (the `--audition` clips) before building anything on the cut.
4. Lock the cut after a rough animatic, before polished graphics. Every later timing change rebuilds captions, graphics and sound from one time map.

## 9. Re-fitting an edit to a replaced voice (long-form)

When a finished silent or temp-voice edit gets its real voice later, anchor the new voice to the old timeline instead of re-editing by hand. What worked across 12 long episodes (**Applied**, approval not recorded):

1. Read the on-screen words already shown at about 2 fps (OCR) and get word timestamps from the real voice.
2. Build candidate anchors: runs of 3 or more script words, then the longest monotone chain (dynamic programming, slope between 0.6 and 3.2).
3. Remap picture and background (music, effects) with `atempo`/time maps between anchors; duck under the voice; normalize loudness.
4. Locate clip ranges in the master by frame signature; discard ranges shorter than 1.5 s and merge contiguous ones.

The first method (sequential boundary plus greedy filter) left segments 2 to 7 s out of place; three episodes were redone with the DP method.
