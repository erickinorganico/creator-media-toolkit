---
name: history-collage
description: "Use this to cut out people or objects from historical photos, integrate them into the background (light, color, shadow) and animate them as a collage with measured transitions, for history-channel style reels."
---

# Cutout + integration + animation + transitions


Requirements: pip install onnxruntime pymatting opencv-contrib-python numpy scipy. ONNX models download by themselves (rembg releases v0.0.0).

## 1. Photo gate (before cutting out)
`python3 cutout_v4.py foto.jpg out.png --check-only [--usage bust | --object]`
- REJECT: subject cut off at the top/sides or at the bottom with a wide cut (legs/torso), < 500 px tall. Do not cut it out: ask for another photo (field advice) or use it as a bust card.
- WARN: another person/large object (--rect x,y,w,h or --pick x,y), very wide silhouette, ΔE < 10, uncertain edge, soft photo, < 1000 px (no more than 1.6x on screen or --upscale 2).
- Touching the bottom edge only with the feet is fine.

## 2. Cutout
`python3 cutout_v4.py foto.jpg cut/x.png --trim --preview` (objects: --object --model isnet).
auto = BiRefNet if there is a GPU or > 12 GB free; otherwise isnet 1024 in letterbox with TTA + vote u2net_human_seg. Matting pymatting + decontamination; soft edge only on the hair (--hair-zone .16), hard paper edge elsewhere. Always open *_check.jpg with Read.

## 3. Background with the same palette
`python3 grade_plate.py fondo.jpg comp/plate.jpg --center cx,cy --zoom z` (1242x2208). Fog card: --fog .86 --blur 3.

## 4. Integration
`python3 integrate.py cut/x.png comp/s3_x --bg '#b9b1a5' --light=-.8,-1 --tone archive --shadow wall --height 1650` (negatives with =).
- archive: B/W -> vintage colorized with the grade_plate palette; match: Lab for color photos.
- Shading + rim light on the beam side, light-wrap, baked grain.
- Shadow wall or floor (draw with REEL.shadow before the cutout). --desat-hue red for objects photographed over color. --paper 6 = paper edge.

## 5. Animation (all through REEL.st(t), 12 drawings/s)
Rising through a trapdoor with squash (outBack + TR.squash + clip at the floor) · C.dropIn + REEL.chain · C.slam (newspaper, poster) · C.paperCurl + red C.portraitCard · C.tornLabel · C.spotlight + scale 1.05 + cream outline · C.shapeFrame hexagon · stepped counter with REEL.bigWord · REEL.audience · TR.boil.
Layers: background, beam, spotlight, shadow, behind, cutout, front, captions, finish (warm grade, vignette, halftone .1, dust, grain).

## 6. Transitions
- Tilt cut: A moves 2 drawings in the current (upward), B arrives moving and settles in ~5 drawings; 12 % displacement + scale so black is not revealed; slight trail.
- Impact glitch: 4 frames = inverted+cyan 2, red/green duotone with stripes 2; on the hit, not on the cut.
- Fog: clouds in the foreground for 0.5 s with a 4-frame dissolve hidden inside.
- Hard cuts within a scene with settling <= 2.5 %.
Rules: 2-3 types, one current, no fades, no repeated punchy zoom, objects enter <= 2 drawings after the cut, every cut with its sound.
Verify with frame sheets: `ffmpeg -ss T-0.2 -t 0.5 -i v.mp4 -vf "scale=180:-1,tile=12x1" corte.jpg`.
