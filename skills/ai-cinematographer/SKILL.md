---
name: ai-cinematographer
description: "Direct individual AI-generated video shots from a storyboard. Use to specify framing, action, camera, lighting, and duration, then review temporal consistency before reuse."
---

# AI cinematography

## Workflow

1. Break the scene into an establishing shot, action, and reaction. Give the model one dominant action per shot.
2. Log reference clearance, aspect ratio, seed when available, and subject anchors. Test the hardest two seconds before generating coverage.
3. Compare opening and closing frames for identity, geometry, and unwanted motion. Reuse the approved keyframe to bridge adjacent shots.

### Shot card

Record shot ID, opening frame, final frame, focal subject, action, camera motion, room for captions, and failure criteria. For a handoff between shots, include one still of the last clean pose. If the generated shot drifts, simplify the action or separate it into an insert and reaction before increasing the number of attempts.
