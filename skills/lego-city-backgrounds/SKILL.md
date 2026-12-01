---
name: lego-city-backgrounds
description: "Build brick-built city backgrounds in Blender from community-built modular buildings (the LDraw Official Model Repository), cleaned of text, instanced in three depth tiers with measured fronts, no adjacent repeats and a micro-scale far row, with focus and camera settings that keep the street as bokeh. Includes an MPD cleaner and an instancing module, both tested. Use for streets behind characters; credit the model authors."
---

# Brick-built city backgrounds

Do not model a street building by building. Reuse buildings the community already assembled, clean them of text, instance them (never copy) and let depth of field turn them into a believable city behind the subject.

## When to use / when not

- Use for streets, skylines and town squares behind miniature characters, in brickfilms and hybrid pieces.
- Not for the subject set itself ([lego-3d-animation](../lego-3d-animation/SKILL.md)), nor for dark interiors ([lego-cinematic-look](../lego-cinematic-look/SKILL.md)). Camera moves that stress parallax: [lego-cinematic-camera](../lego-cinematic-camera/SKILL.md). Render queue: [lego-renderfarm-production](../lego-renderfarm-production/SKILL.md).

## Inputs and tools

- Models from the **LDraw Official Model Repository** (OMR): free `.mpd` files of real building sets. Licences are CCAL 2.0 or CC BY 4.0: **credit the model authors and LDraw.org in the video description**; the manufacturer does not sponsor or endorse. Each model's author and licence are in its header lines.
- The set page on the OMR site (`library.ldraw.org/omr/sets`) carries the link to the `.mpd` file. Download heavy data to your large drive, not the system drive, and keep a receipt with SHA-256 per file.
- An LDraw importer for Blender (ImportLDraw, GPL: see [lego-3d-animation](../lego-3d-animation/SKILL.md) for settings).
- [mpd_clean.py](../../tools/brickfilm-kit/mpd_clean.py): strips figures, signs, letters and printed parts from a model. [street_instances.py](../../tools/brickfilm-kit/street_instances.py): measures, instances and reports a row of buildings.

## Procedure

1. **Choose buildings at consistent scale** and assign tiers. Foreground (the street row, sharp or lightly blurred, 1.0 scale), middle row (0.8), far row of micro-scale models about 1.2 m behind (0.4-0.5). The micro row forces perspective: it makes the street look much deeper than it is.
2. **Clean each model:**

```
python mpd_clean.py model.mpd model_clean.mpd --report report.json
```
   It removes figure parts and figure/sign/letter/marquee/sticker/banner/flag sub-models (with every reference to them) and turns printed parts into plain ones (`3069bp12.dat` becomes `3069b.dat`). It cannot see a shop name spelled with separate tiles: look at the facade. Keep header lines, they carry the credit.
3. **Import each model once** into its own collection (`MOD_<set>`), with the instance offset at the centre of the base plate. Importing a modular takes about 8 s, and seven buildings make about 15 MB of `.blend`.
4. **Measure the front.** Models have no standard front. For every new model, test four rotations (0, 90, 180, 270) with the street camera and write the angle in a table `FRONT = {"set": degrees}`. Measure the footprint BEFORE excluding the collection from the view layer, because excluded objects stop updating `matrix_world`.
5. **Place rows** with `place_row` (collection instances, step of one 32-stud module, 0.256 m, never repeating a building next to itself, at most two in a row of the same):

```python
from street_instances import place_row, repetition_report
front = place_row(sources, y=0.0, x_start=-0.9, x_end=0.9, seed=4, front_degrees=FRONT, name="front")
mid   = place_row(sources, y=0.45, x_start=-1.2, x_end=1.2, seed=9, scale=0.8, name="middle")
micro = place_row(micro_sources, y=1.10, x_start=-2.0, x_end=2.0, seed=2, scale=0.4, name="micro")
print(repetition_report(front))
```
6. **Text:** the near row uses buildings without built letters (some models spell a year or a shop name with bricks). Any figure or text goes in the composition, not in the model.
7. **Camera and focus** (minifigure scale, camera about 4 cm high, 35 mm lens, tilt up about 5 degrees): f/2.8 erases the city entirely; f/11 gives legible bokeh; f/22 is nearly sharp. Choose the f-stop from the sharp zone you need ([fstop_calc.py](../../tools/brickfilm-kit/fstop_calc.py)); the street should read as shapes and lights, not as detail competing with the actor.
8. **Light the street:** the same hard key and coloured back light as the subject; give the far row points of light (windows) and let a little mist or darker value separate tiers. Keep the horizon below the subject's eyes unless the shot is a crane.
9. **Preflight:** look-dev at 960x540, 12 samples (about 40 s per frame in the original run), check facades to camera, no readable text, no ugly gaps; then two frames on the GPU; only then the farm job (unique name, size and hash verified at the destination before the JSON).
10. **Check the largest planned camera move:** the horizon line, the parallax between rows (near row should slide faster than far) and any repeating pattern. Do it on 3 frames of the move, not the first one.

## Rules learned

- Always collection instances, never duplicated geometry.
- A near row without letters built from parts; a far row can keep them because it is out of focus.
- Vary spacing, silhouettes (heights), signage-free colour accents and window lights so a short row does not read as a pattern.
- Do not make another farm, use paid services or agents for this; the whole path is free files plus Blender.

## Review criteria

- No readable text on any facade; no minifigure left in a window; every facade faces the camera.
- `repetition_report`: longest adjacent run 1; no source over about a quarter of the row.
- At the biggest move, rows slide at different speeds; no gap shows the ground or sky between buildings; the subject stays in focus.
- Credits written for every model used.

## Proven vs experimental

- **Proven in production:** the OMR route, the instancing and measuring rules, the micro far row, f-stop figures, the preflight order.
- **Tested here:** `mpd_clean.py` on a real OMR model (a small van with a figure and printed windscreens: it removed the figure sub-model and its reference and plain-ified two printed parts); `street_instances.py` on synthetic buildings in three tiers (renders; the report shows no adjacent repeats). Not tested here: ImportLDraw on a full modular building, the measured front table of real sets, a camera move over the street.

## Worked example

```
python tools/brickfilm-kit/mpd_clean.py van.mpd van_clean.mpd
removed 2 items, plain-ified 2 printed parts; 3 files kept -> van_clean.mpd
python tools/brickfilm-kit/street_instances.py --demo out/
front {'buildings': 8, ..., 'longest_adjacent_run': 1}
```
The demo builds five synthetic buildings, instances them in a front, a middle and a micro row (8, 12 and 40 instances), excludes the sources and renders one frame at f/8: three layers of roofs, the nearest sharp. Replace the synthetic buildings by cleaned and imported models for the real thing.
