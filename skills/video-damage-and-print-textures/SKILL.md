---
name: video-damage-and-print-textures
description: "Use when a coded video (HyperFrames, canvas, PIL + ffmpeg) needs analog video damage, old-film screen, CRT, grain, line screen, halftone, 1-bit, negative or slice-glitch textures on stills, footage or text."
---

# Video damage and print textures, by code

Apply these textures as frame overlays or image-processing passes. Preview the effect at delivery resolution.

Use textures to **change the state of a picture while it holds** (grain → line screen → halftone → negative → 1-bit) and to **mark a beat** (a damage hit on a word). They replace zoom bumps and slides.

## 1. Video damage overlay (tape drop-out)
A separate frame, drawn on black, composited **above everything including the text** with `mix-blend-mode: screen`, one new frame per video frame.

Recipe at half resolution (540×960), upscaled bilinear:
- **Static**: `random^7 × (0.10 + 0.07·level)` on all channels.
- **Tracking bands**: `level…2·level+2` horizontal bands, 5 to `16 + 26·level` px high; horizontal noise blurred 21–91 px wide, hard-thresholded (`(n − .5)·9`), sine envelope top to bottom, random tint from white, white, cyan, magenta, yellow.
- **Drop-out lines**: `1+level … 4+3·level` white lines 1–2 px high, 40 px to half the width.
- **Head-switch bar**: 16 px of noisy bright band at the very bottom, always.
- **Level 3 only**: one wide roll bar (40–130 px) of soft textured noise with a tint. A flat-colour bar looks fake; it must be textured.

Usage pattern:
- Pre-render a pool (10 frames of level 1–2, 6 of level 3) and pick at random per frame, flipping half of them horizontally.
- Base level 1 with ~30 % of frames skipped (damage that never stops reads as a filter); level 2 for 3–4 frames at a section start; **level 3 for exactly three frames on a word**.
- On each heavy hit, displace the scene's text for two frames (`x: +16, skewX: 7°` then `x: −11, skewX: −5°`, back on the third) and play a 0.2 s burst of gated high-passed noise.
- An overlay frame that starts on the first frame of a scene needs inline `opacity:1`; a tween at t=0 may not apply.

## 2. Dark background
Blue-black `rgb(10,11,16)` with a soft radial lift at the centre, then scan lines: every 4th row ×0.74 and the next ×0.87. Or a painting dimmed to 24–30 % brightness and 35 % saturation with the same scan lines. White text needs no shadow here. For cards, add ~90 specks of dust (2 px, grey 60–170).

## 3. Old-film screen
Per frame: greyscale with autocontrast and a 0.8 px blur; contrast ×1.18; **flicker** (gain 0.80–1.08, random per frame); coarse noise ±15; up to three **vertical scratches** at fixed x that jitter ±3 px and appear 75 % of the time; 2–6 **dust blobs** (2–7 px, dark or light); **gate weave** (roll the frame −3…+3 px vertically); warm tone (1.0, 0.98, 0.93).
Gate: rounded rectangle (radius 64, inset 34) blurred, multiplied by a vignette `1.12 − 0.5·d^2.2`. Show it as a band on near-black (`y ≈ 555`, 1080×810 for 4:3 footage). Yellow `#F6D420` words spread across the band work once per piece.

## 4. CRT set
Picture scaled into a TV body with rounded screen, scan lines and a slight glow; step the set's scale up in 4–5 jumps (0.40 → 0.86) instead of a smooth zoom. A word **inside** the screen is drawn into the picture before the TV treatment, blurred 3 px, so it sits under the scan lines; words outside go in CSS perspective.

## 5. Grain, line screen, halftone
- **Grain**: gaussian noise generated at half size and upscaled (coarse), `±36·k`, plus contrast `1 + 0.14·k`. `k` 0.35 on cards, 0.6–1.0 on holds. Change the seed when the hold changes.
- **Line screen**: wash the picture 22 % toward paper `(252,238,214)`, then diagonal lines at 38°, period 10 px, 30 % duty, 50 % paper.
- **Halftone dots**: grey → blurred by the cell size → dot radius `sqrt(1 − g)·cell·0.74` on a 45° grid, cell 11 px; two inks: `(18,22,48)` on paper `(244,232,206)`.

## 6. Pixel grid, 1-bit, negative, slices, tints
- **Pixel grid**: darken a 1 px line every N px in both directions, size-independent; hides the softness of 320×240 footage shown large.
- **1-bit dither**: ordered dither in cells of 4–6 px; tint it afterwards (cyan on black reads as a terminal).
- **Negative**: invert, then brightness ×0.72 so white text on top stays readable.
- **Slices**: cut 8–14 horizontal slices and shift them ±120–260 px; **two frames only**, between two states of the same picture. Clamp the slice to the frame.
- **Duotone tints**: map luminance to a two-colour ramp (yellow, green, blue, sepia, cyan, mono, violet); alternate tinted and untinted images in a match cut.

## 7. Finishing pass over the whole video (ffmpeg)
`split` → highlights only (`lutrgb` with `max(0,val−175)·3.2`) → `gblur=sigma=26` → `blend=screen` at 0.22; `rgbashift=rh=-1:bh=1` always and `rh=-6:bh=6` for 0.1 s on emphasised words and section starts; `eq=eval=frame:brightness=…` for a 4-frame flash decaying from 0.16 on section starts; `noise=alls=7:allf=t`; `vignette=angle=PI/11`. Grain inflates the file: cap with `-maxrate 10000k`.

## Rules of use
- One texture change per hold; two at most. Never the same texture on two consecutive shots.
- Damage goes on dark moments and on cuts into a new section, not over a bright painting for seconds.
- Low-resolution footage always gets a treatment (grid, old film, 1-bit, strip, TV); never full-bleed raw.
- Check text legibility on a snapshot after every texture: line screen and halftone raise the background brightness.