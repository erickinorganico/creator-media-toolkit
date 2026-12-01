# Color for recorded footage

Order: inspect and normalize, correct exposure and white balance, match cameras, then (only if the brief wants one) a creative look. There is no universal LUT or palette. Tools: [`color.py`](../../../vendor/ffmpeg-skill/scripts/color.py), [`probe.py`](../../../vendor/ffmpeg-skill/scripts/probe.py), [`look.py`](../../../vendor/ffmpeg-skill/scripts/look.py), plus your NLE's scopes. Commands and gotchas are **Upstream** (ffmpeg-skill documentation) unless marked.

## 1. Inspect the source first

Record for every source: transfer function, primaries, matrix, range (limited or full), bit depth, pixel format. `probe.py clip.mov --analyze` flags `looks_like_log`.

- **10-bit is a container fact, HDR is a color fact.** Trust the transfer (PQ, HLG, Dolby Vision) rather than the bit depth. Action cameras are often 10-bit SDR: do not tone-map them.
- **HDR (phone HDR10, HLG, Dolby Vision)** re-encoded through an SDR path goes flat. Decide: keep HDR for HDR destinations (the scripts keep the 10-bit path and tags), or convert for SDR destinations.
- **Log (S-Log, V-Log, C-Log, D-Log)** looks grey and low contrast but is tagged SDR. Apply the manufacturer's `.cube` first.
- A technical LUT (Log to Rec.709) is not a creative look. Keep them as separate steps and separate nodes.
- Do not apply a Log LUT to SDR footage, and do not fake HDR detail from SDR.
- Wide-gamut SDR (BT.2020 SDR) still needs a conversion before a Rec.709 deliverable; retagging only relabels, it does not convert.

## 2. Convert, tag, correct

```sh
# HDR to SDR Rec.709, real tone mapping (hable default; mobius keeps more highlight detail)
python3 vendor/ffmpeg-skill/scripts/color.py iphone_hdr.mov --to-sdr
python3 vendor/ffmpeg-skill/scripts/color.py iphone_hdr.mov --to-sdr --tonemap mobius --peak 1000
# Log to Rec.709 with the camera maker's LUT (then clamp legal levels in the same encode)
python3 vendor/ffmpeg-skill/scripts/color.py log.mov --lut to709.cube --legalize bt709
# creative look at partial strength
python3 vendor/ffmpeg-skill/scripts/color.py clip.mp4 --lut look.cube --lut-strength 0.6
# wrong tag only, no re-encode
python3 vendor/ffmpeg-skill/scripts/color.py wrongly_tagged.mp4 --retag bt709
# primary correction: exposure, contrast, white balance, three-way, levels, curves
python3 vendor/ffmpeg-skill/scripts/color.py flat.mp4 --correct --exposure 0.3 --contrast 1.1 \
  --saturation 1.05 --temperature 5600 --tint -0.05
python3 vendor/ffmpeg-skill/scripts/color.py flat.mp4 --correct --gamma 1.2 --lift 0.04 --gain -0.03
```

Tone mapping 4K runs about real time, so cut first, grade the cut. Keep ProRes masters at source color: `export.py --preset prores` does not retag. Dolby Vision profile 8 phone clips have an HLG base layer: `--strip-dovi` keeps HDR, `--to-sdr` tone-maps.

## 3. Normalize once, then match

1. Put every source into the timeline color space once (one conversion, not stacked ones).
2. Correct exposure and white balance per source on a neutral reference (a gray card or a white wall) before any look.
3. Match cameras: show original and graded frames at the same timestamp side by side (`look.py before.mp4 --compare after.mp4 --at 4`), and compare on scopes (waveform for exposure, vectorscope for hue and saturation, parade for balance) at each cut between cameras. Match skin tones first, then blacks, then highlights.
4. Protect intentional lighting (practical lamps, a window glow), skin tones, deep blacks and highlights. Do not "fix" a stylized scene to neutral.
5. Check shot-to-shot at the actual cuts, not only each shot alone.

## 4. Legal levels and color tags

- Keep video within legal range for broadcast-style deliverables (`--legalize bt709` or `ebu-r103` clamps without altering anything else).
- SDR deliveries: H.264, `yuv420p`, tagged BT.709. A source tagged BT.601 (`smpte170m`, `bt470bg`) has its pixels converted to the BT.709 matrix by every re-encode.
- An RGB still (logo, PNG, emoji) is converted to BT.709 YUV explicitly; a color the tools draw (pad, text, captions) is drawn in BT.709 too, so pure red stays red.
- On a Mac-first audience: a project in Rec.709-A exported with Rec.709 / gamma 2.4 tags looks lighter and washed out on Macs, iPhones and Chrome compared with the editor viewer. In DaVinci Resolve set the Color Space Tag and Gamma Tag to "Same as Project" when the project is Rec.709-A. **Upstream.**

## 5. Graded masters, grain and overlays

- Screen or add blends with grain or light-leak plates: do them in RGB (`gbrp`) or RGBA with correct alpha. Neutral chroma in YUV is not zero and an overlay can leak magenta. Measure the plate's luma and open the result: a configured overlay can be invisible. **Proven** in a recorded incident: an amber leak turned magenta under `screen` on YUV and mixing in RGB fixed it.
- Grain increases file size; if it inflates the export use CRF 24 with `-maxrate 5500k -bufsize 11000k`. **Applied.**
- The amount of wear, shake or cadence belongs to the brief; do not simulate film with automatic jitter.

## 6. Pass/fail checks

- [ ] Every source has a recorded transfer and a conversion decision; no HDR or Log source went through an SDR path unconverted.
- [ ] Cuts between cameras: skin, blacks and highlights match at 1x on a calibrated or at least consistent monitor, and on the scopes.
- [ ] Original vs final compared at the same timestamp for each source and at each cut.
- [ ] Output tags: BT.709, `yuv420p`, correct range; export compared to the editor viewer on a second device.
- [ ] No clipped highlights or crushed blacks introduced by the look; creative LUT at a deliberate strength.
