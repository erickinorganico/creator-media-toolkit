---
name: edu-episode-direct
description: "Write the direction of a 2D vertical educational episode: a shot table with a reading per shot, acting per phrase, camera values, reverse shots with a foreground back-of-head, table two-shots, detail inserts, entrances, the ellipsis for hidden actions, imagination bubbles, drawn crayon-style explanation scenes composed vertically, the single payoff zoom, and the fast loop (edit, audit about 1 minute, stills) that needs no video render. Use after prepare and before produce. Includes framing geometry as ratios, a shot-table template and a checker, review criteria and lessons from three produced episodes."
---

# Episode stage 2 of 3: direct

After [edu-episode-prepare](../edu-episode-prepare/SKILL.md), before [edu-episode-produce](../edu-episode-produce/SKILL.md). You are the **author**: you rewrite the shot table, the episode state and the cue-relevant timing of the production folder. You do not hand in recommendations.

## When to use / when not

Use to turn a timeline of voices into shots, acting and camera for a vertical (1080x1920, 30 fps) episode of busts and crayon scenes on a locked set. For stickman or 3D productions use their own direction skills. For arms/IK contact, parallax cameras and frame QA in a code-drawn engine see [ik-arm-contact](../ik-arm-contact/SKILL.md), [depth-camera-2-5d](../depth-camera-2-5d/SKILL.md), [code-animation-qa](../code-animation-qa/SKILL.md).

## Inputs and tools

- `timeline.json` and phrase/word times from prepare ([tools/edu-episode/build_timeline.py](../../tools/edu-episode/build_timeline.py)).
- A copy of [templates/edu-episode/shots.csv](../../templates/edu-episode/shots.csv); the table checker `python tools/edu-episode/check_shots.py shots.csv timeline.json` (gaps, overlaps, long shots, same-scale runs, cuts near each line start).
- In an engine: the audit (per-frame framing/coverage) and the stills tool. The audit report must name the shot, the character and how many pixels it sticks out, plus a suggested correction.
- Pose atlas with `closed / speaking / open` cells per pose; the framing calculator of your engine (or the ratios below).
- Optional starter character with many expressions: [claude-animation-base](../../vendor/claude-animation-base/README.md).

## The fast loop (do not render video to review)

1. Edit one block of shots.
2. Run the audit (about **1 minute**). Read the report: shot, character, px out of frame, suggested fix.
3. Run the stills sheet (one frame per shot), or a **strip** for one action at chosen times (for example 25.60, 25.70, 25.75...).
4. Look at the images yourself. Repeat until: 0 failures **and** a sheet that reads without sound.

Observed cycles: 332 -> 60 -> 3 -> 0 failures (4 passes, about 4 min) and 140 -> 0 -> 76 -> 2 -> 0 (5 passes, about 3 min). A first failure count in the hundreds is normal while the table is a stub.

## Plan before code (5 min)

For each line of the timeline decide: what the character thinks and wants; what the audience sees; what the cut adds. **A shot is a reading.** Change scale or perspective every **2-3 s**. Cut on the beat: about **0.12 s before the voice** or inside the measured pause (phrase times come from the timeline). Do not cut for the sake of cutting; vary shot size, perspective and push-ins with a reason.

## Shot grammar (recipes)

| Need | Recipe | Notes |
| --- | --- | --- |
| Speaker, emotion | **Single**: one bust, framing from the calculator, automatic halo/backdrop | Use for the line that carries a feeling |
| **Reverse shot** | Single of the listener plus the **speaker seen from behind** in the foreground (back-of-head, `fg`), base far below the frame, in the opposite corner | The foreground head must never cover the listener's face or the caption |
| Two or three characters with objects | **Table shot**: actors behind the table, cropped at the table line | Nobody is drawn on top of the board |
| Object detail | Table shot with no actors, camera anchored so the object sits at screen x about 50 % and y about 52 %, zoom 1.5-2 | Used for the hook and for contact moments |
| Entrance | Slide in over 0.4 s from the side, then a **small hop** on settling | |
| **Ellipsis** for a hard action (plug in, pour, insert) | Reaction shot -> cut exactly **on the sound** -> result already settled | The audience never needs to see the act |
| Imagination | A thought bubble or a crayon scribble over the head; the real world stays intact | |
| Payoff to camera | Frontal poses plus a zoom punch: camera key at 0.12 s with ease-out | Silence before it; hard cut after |
| Explanation | A drawn scene on a flat color/kraft background, **composed vertically** | See "Crayon scenes" |

Direction vocabulary for gags: *space remembers* (set state is a function of time, so a moved object stays moved); *object takes territory* (a growing prop on the table across shots); *reveal with a small cause* (cut to detail that returns the missing information); *one punch* (the only zoom of the episode, unless the brief asks for motivated variety).

## Acting

- A pose is written `atlas:closed/speaking[/open]`. The lip only moves between pairs. A fixed open-mouth pose is valid only for short syllables ("No.", "Yes.").
- Change gesture **at phrase boundaries**; do not repeat the gesture of the previous shot.
- Personality as motion (example cast, make your own):
  - the know-it-all: quick, shows off with chin up and eyes closed, **rectifies for real**;
  - the curious one: heavy, leans toward what intrigues, jumps with a stretch;
  - the expert: serene, nods rarely, saves the gesture for the key word.
- Automatic in the engine: nod at the start of each phrase, listener nod, blink in silence, breathing and sway out of phase. You add `lean`, `hops`, `dy` and **pencil accents** (question mark, sparkle, sweat, burst lines) tied to a reaction. **No continuous agitation.** Nod and bounce must be tied to intention per phrase, never to instantaneous loudness ([cartoon-motion-stability](../cartoon-motion-stability/SKILL.md)).
- Forbidden items live in the channel file (cells that hold a prop, a hand asset that does not fit, mirrored versions of a character).

## Geometry (not negotiable) as ratios at 1080x1920

- Without a table, use the framing calculator: bust base at about y = 1935 (just under the bottom edge; it already subtracts the maximum lean), head-box height H and x computed, zoom up to the character's `zmax`, pivot at the chin.
- A short-necked character needs a **larger** head box (about 1345 px, roughly 70 % of frame height), not smaller. A character that leans a lot needs a lower base (about 1994).
- With a table, nobody draws over the board. Physical contact: the connector is drawn already **seated** in the port.
- A shot that starts on an object and then moves to a character may not show a headless body: split it into a detail shot plus a character shot.
- In close-up nudge x by 5-25 px per shot if a finger or arms displace the head box.

## Crayon scenes (explanation drawings)

- Compose top to bottom so the drawing **fills 9:16**. Put labels between y = 150 and 1500 *after* the camera is applied; check each label at the zoom extremes.
- Each stroke is revealed **with the phrase that names it** (phrase times from the timeline).
- Big drawings: beads about 30 px radius, products at scale 1.6-1.8; nothing empty at the end; fade outlines that already did their job.
- Helper vocabulary to have in your engine: line, hatch (shading), label, flow arrows, dot, bolt, burst, and object drawers for the props on your set; rect and circle point helpers.
- Every crayon scene keeps a **fact / analogy / imagination** distinction: say analogy aloud; draw imagination as a doodle.

## Episode state and engine hooks

See [references/engine-hooks-and-lessons.md](references/engine-hooks-and-lessons.md): camera anchoring (`px,py` world point lands at `sx,sy` screen), per-episode props hooks, hidden props, extra captions without audio, multi-span silences, light that switches several times, scenes with no visible characters (darkness with eyes, a different environment drawn once and cached), and the lessons of episodes 2 and 3.

## Montage / rhythm

Mean shot length 2-3 s; mix of single, reverse, table, detail and crayon so no kind runs more than about 3 s at the same scale; one punch; the final shot holds the sign-off card. `check_shots.py` verifies these on the table; it does not see pixels.

## Sound design (planning only)

While directing, mark the sound-bearing action of each shot in the `note` column (entry, hit, "?", stroke, page, click, light, bounce, scribble). Times of cues must equal the shot times. Details in [edu-episode-produce](../edu-episode-produce/SKILL.md).

## Review criteria (ready to produce when)

| Check | Pass when |
| --- | --- |
| Audit | 0 failures; no gaps; whole duration covered |
| Sheet | one frame per shot reads without sound; each shot has a visible reading |
| Insertion | the plug/pour/insert act is never visible |
| Strips | entrances, jumps and the ellipsis checked frame by frame |
| Geometry | every head, ear and horn inside frame; no headless body; foreground head covers no face |
| Crayon | fills the frame; labels in 150-1500; strokes revealed with the naming phrase |
| Variety | no repeated gesture across adjacent shots; one punch; cuts near line starts (`check_shots.py`) |

## Proven vs experimental

- **Proven in production:** the audit + stills loop; recipes for single/reverse/table/detail/entrance/ellipsis/imagination/punch; the geometry lessons (use the calculator's base including lean; short-neck head box larger; split detail-to-character shots); crayon scenes that fill the frame; props hooks for episode-specific objects.
- **Experimental:** cut every 2-3 s and "one zoom" are targets, not verified retention rules; later feedback asked for motivated variety (roughly a visual change every 3 s) instead of a single zoom for the whole piece.
- **Not verified:** the engine named here is not packaged; ratios are from one engine at 1080x1920.

## Worked example (invented)

Line 04 (2.6 s): "Make the climb longer." Shot 5: reverse. Listener (the know-it-all) in a single, chin down, eyes narrowing; foreground back-of-head of the curious one in the lower-left corner; cut at 8.72 s (0.12 s before the voice at 8.84). Pencil accent: a sweat drop at 9.4 s. Shot 6 at 10.3 s: table detail with a plank sliding in (cue on contact). Audit after the pass: 2 failures (plank x out of frame by 14 px) -> fix -> 0.
