---
name: depth-camera-2-5d
description: "Move a virtual camera over illustrations or photos with a depth map (2.5D parallax in WebGL or canvas) without rubber-band stretching, double figures, edge strips or elements peeling off the image: depth map preparation, parallax limits in pixels, camera margin and minimum zoom, pan and orbit smoothing, a parallax-occlusion shader recipe, focus plane, a front layer that hides characters behind objects, blink masks, cut effects and numeric QA. Use when a still plate needs depth-based camera motion or a character must be covered by foreground objects. For flat pans over coded backgrounds use living-backgrounds-code; for frame-by-frame error checks use the QA steps in stickman-video."
---

# Depth camera 2.5D

An illustration plus a depth map plus a virtual camera. The failure modes are always the same: rubber-band stretch (goma), doubled figures, strips at the edges, and characters or props that slide off the image. This skill gives the limits that removed them in a pilot, with the measured before and after.

## When to use, when not

Use when a painted or generated plate must feel three-dimensional with a camera push, pan or orbit, or when a character sits in the plate and an object in front must hide part of it. Do not use for a flat coded background (`living-backgrounds-code`), for a full 3D scene (`cartoon-studio`), or for photos of real people where the depth edge would distort faces (keep the move under 12 px parallax).

## Inputs and tools

- Plate at 1920 wide minimum, a depth map for it (any monocular depth estimator; the pilot used a small ONNX depth model), a canvas or WebGL page with `render(t)` that has no state, a per-frame scanner (see `references/qa-numbers.md`).
- Browser rendering and ffmpeg encoding as in `stickman-video` (`references/render-qa-delivery.md`).

## Procedure

### 1. Depth map

1. Normalize to 0..1 (1 = near). Use percentiles, not min and max, so a single outlier does not flatten the rest.
2. **Dilate near regions by 4 px**, then two 3 px box blurs. This widens depth edges so the parallax tear does not show a hard seam.
3. Keep the **raw** map aside: the front-layer mask uses it, not the softened one.

### 2. Parallax limits (at 1920 wide)

| Quantity | Limit |
| --- | --- |
| Maximum parallax shift | **22 px** (PAR_MAX) |
| Camera margin | **26 px** (CAM_MARGEN): the crop always stays inside the plate |
| Maximum visible tear at depth edges | 12 px target, 23 px worst accepted |
| Minimum zoom `z` | `z >= (960 cos r + 540 sin r + 26) / 960` for a roll of `r` radians: the rotated crop must still be inside |
| Pan smoothing | `kp` 0.05 to 0.1 (exponential follow of the target) |
| Zoom change per frame | `dz * kd <= 0.04` |
| Orbit | 20 to 40 px of parallax, never more than the 22 px limit on the near plane |

If any measure exceeds its limit, shorten the move; do not strengthen the depth.

### 3. Shader recipe (parallax occlusion mapping)

- Search **from the near side**, with `uN` steps of about one per 4.5 px of maximum shift, then **3 bisection steps** to refine.
- Sample colour at the hit; if the hit lands on a depth cliff, blend toward the neighbour colour instead of stretching.
- Edges: clamp UVs inside the margin; never sample outside the plate.

### 4. Focus plane

Choose the depth where the character is (`parPunto`). The focus plane does not shift; planes in front shift against the pan, planes behind shift with it. Keep the character's depth at the focus plane so the character stays attached to the plate.

### 5. Front layer (hiding a character behind an object)

- Threshold = mean depth of the character's spot and of the occluding object. Everything nearer than that is drawn **after** the character, using the raw depth map as a mask.
- Move characters by the displacement of the point of the plate they stand on, so they do not slide.
- Check the mask edge at 100 percent zoom: a halo means the threshold sits too close to the character's depth.

### 6. Eyes and small life

Blink with an eyelid built from an image-derived mask: 0.14 s every 3 to 5.4 s. Add a slight breathing of the focus plane (under 2 px) so a still plate does not feel frozen.

### 7. Cut effects between plates

- Flash: peak at most **45 percent of the screen**, 4 to 6 frames, never a pure white frame that washes the image.
- Tinted bone cut: a one-frame tint between two plates for a hard cut.
- Whip: average of **25 copies** of the plate shifted along the move, then fade to the next plate.

## Montage, rhythm, transitions

A depth move needs 2.5 to 5 s to read. Cut on voice phrases; do not move the camera on every beat, because a constant move turns into noise. Hold still on emotional lines; move on information.

## Sound design

One sound per move: a low whoosh for a push, a soft room tone shift when the camera crosses a plane. Keep the voice at least 8 dB over any bed (`stickman-video`, `references/sound.md`).

## Review (pass or fail)

- [ ] Parallax shift at most 22 px; margin 26 px respected; no strip at any edge in any frame.
- [ ] Tear at depth edges at most 12 px (23 px accepted only in one frame).
- [ ] No double figure when the camera orbits.
- [ ] A character stays attached to the plate during the move (measure the offset of two landmarks).
- [ ] The front layer hides exactly what it should, without a halo.
- [ ] Flash never washes a frame (mean luma under 205).
- [ ] Contact sheet at 2 fps and close crops of every depth edge.

## Proven vs experimental

| Item | Status |
| --- | --- |
| The limits above and the QA metrics (max displacement from 284 px to 22 px, tear from 254 px to 23 px) | **Proven** in one pilot of a long video; the producer reviewed the result after the fixes |
| Front layer from the raw depth map | **Proven** in the same pilot |
| Use across a whole 10-minute video | **Experimental**: not shown as shipped |

## Worked example (generic)

A 1920x1080 painted living room, depth from a small estimator. Camera pushes from z = 1.0 to 1.08 over 4 s with a pan of 18 px. `parPunto` is the sofa at depth 0.55; a table at 0.72 hides the child's feet, so the front layer threshold is `(0.55 + 0.72) / 2 = 0.635`. Measured: max displacement 21 px, tear 11 px, no strips. The flash at the cut peaks at 38 percent of the screen.
