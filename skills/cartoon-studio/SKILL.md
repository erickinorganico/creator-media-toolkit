---
name: cartoon-studio
description: "Decide and plan how to make a cartoon with flat 2D characters inside lit 3D sets: choose between a flat coded scene, 2.5D depth parallax and a lit 3D set in Blender, build characters as flat SVG or PNG planes with emission materials, motivate acting and camera, sync to a voice track by local speech recognition without regenerating the voice, and use a Blender control server in a safe mode on loopback. Use when a project wants the cartoon look with real lights, shadows and camera depth. For pure coded 2D stickman scenes use stickman-video; for depth over a plate use depth-camera-2-5d; for 3D rigged characters use a dedicated 3D animation skill. This skill is a planning guide, not a validated end-to-end pipeline."
---

# Cartoon studio (flat characters in lit 3D sets)

Honest scope: the sources describe the principles and the tool setup, not a shipped pipeline. Everything below is a plan to try, marked as such.

## When to use, when not

| Need | Use |
| --- | --- |
| Quick, many shots, flat look, cheap render | coded 2D (`stickman-video`) |
| A painted plate with a camera move | 2.5D (`depth-camera-2-5d`) |
| Real lights, shadows, depth of field, orbit cameras around flat characters | this skill (Blender set) |
| Rigged 3D characters | a 3D animation skill, not this one |

Decide with a test: render one shot in each route, compare cost per second and look, then pick. If the story needs more than about 20 shots, the 3D route needs a render budget first.

## Inputs and tools

- Characters drawn as vector or PNG with transparency; script and a single voice take.
- A 3D application with scripting, and optionally a control server that lets an assistant drive it. Pinned references: [`../../vendor/blender-skills`](../../vendor/blender-skills), [`../../vendor/blender-mcp`](../../vendor/blender-mcp) (optional), [`../../vendor/claude-animation-skill`](../../vendor/claude-animation-skill).
- A local speech recognizer for word timings.

## Procedure (plan)

1. **Voice first.** One take. Never regenerate it to fix timing; move shots to the voice.
2. **Word timings** with a local recognizer; save as JSON.
3. **Characters**: flat planes with an emission (unlit) material so their colours stay as drawn; separate planes for head, body, arms to allow acting. Add a thin outline mesh or a dilated alpha for readability.
4. **Set**: simple lit geometry, one key light with shadow, one colored rim, a floor that catches a soft contact shadow. Keep objects few.
5. **Acting and camera**: every move has a reason in the line being spoken; push on emphasis, hold on reaction, avoid constant drift.
6. **Control server safety**: run it on loopback only, in a restricted mode that does not run arbitrary shell commands, and keep scene files under version control. Never expose it on a network.
7. **Render** a still per shot first; render video only after the stills pass review.
8. **Sound and delivery** as in `stickman-video` (`references/sound.md`, `references/render-qa-delivery.md`).

## Montage and sound

Same rules as the coded route: cut on phrases, one sound per visible action, voice at least 8 dB over the bed, master -14 LUFS.

## Review (pass or fail)

- [ ] The look is cartoon: flat colours remain flat under the lights (no shading on characters unless intended).
- [ ] Shadows are consistent with one key light.
- [ ] Every camera move is motivated by the line spoken.
- [ ] Voice file unchanged; shots timed to words within 40 ms.
- [ ] Cost per second recorded and compared with the coded route.

## Proven vs experimental

| Item | Status |
| --- | --- |
| Principles (flat characters, lit sets, motivated camera, voice sync by recognition, safe control server) | **Documented in sources** |
| End-to-end pipeline producing a shipped video | **Not shown in sources; experimental** |
| Cost and time comparison | **Not measured** |

## Worked example (generic)

A 20 s test: two flat characters talk across a kitchen table in a 3D room. One key light from the window, rim light orange. The camera pushes 6 percent over the punchline line and holds on the reaction. Result to record: render time per second, look versus the coded version, and the decision for the series.
