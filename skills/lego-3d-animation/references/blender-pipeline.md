# Writing the scene script: modules to build, with portable snippets

The production engine behind these skills is private. These are the pieces you need to rebuild (each is 30–100 lines of Python) and the Blender calls that matter. A tested, public starting point is `examples/production/brickfilm/scene.py`.

## Module list

| Module | Purpose |
|---|---|
| config | metres per LDU (0.0004), stud 0.008, plate 0.0032, brick 0.0096; script arguments after `--` |
| scene | empty scene, fps, frame range; twos; Cycles; compositor; save |
| ldraw | import `.ldr`, return root and meshes sorted by leading number; part number from a mesh name |
| minifig | write figure `.ldr` text (pure Python) |
| rig | classify parts; key a pose per frame from curve dictionaries |
| faces | decal + atlas cell keying; atlas drawing in Pillow (not available inside Blender's Python unless you install it, so draw the PNG beforehand) |
| materials | emission-only, emissive copy of an LDraw material (LEDs), atlas screens, plain plastic |
| lights | light helper that aims at a target; night world with volume; day world |
| set | sky gradient, moon disc, bokeh discs, neon tube (bevelled curve), cable (bezier), bulb |
| fx | spark trails, ballistic spark bursts, dust (Geometry Nodes with animated 4D noise) |
| cameras | one camera per shot with a timeline marker; shake; jolt |
| util | easing, curve interpolation, matrices, resting pose, keyframe helpers |

Conventions: figure faces -Y; cameras at -Y looking toward +Y; meters; angles in degrees in rig curves.

## Order of the build (always)

`new scene -> import set/figures/props -> rig + face -> extra set -> lights/world -> animation -> FX -> cameras -> apply twos -> Cycles settings -> compositor -> save`.

## Snippets that matter

Twos with layered actions (Blender 4.4+/5.x has no `action.fcurves`):

```python
def fcurves(action):
    curves = list(getattr(action, "fcurves", []))
    if not curves:
        for layer in getattr(action, "layers", []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    return curves

def set_interp(idb, mode):
    ad = getattr(idb, "animation_data", None)
    if ad and ad.action:
        for fc in fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = mode

def apply_twos():
    for o in bpy.data.objects:
        set_interp(o, "LINEAR" if o.type == "CAMERA" else "CONSTANT")
    for d in bpy.data.cameras: set_interp(d, "LINEAR")
    for d in bpy.data.lights: set_interp(d, "CONSTANT")
    for m in bpy.data.materials:
        if m.node_tree: set_interp(m.node_tree, "CONSTANT")
```

Simpler alternative used in the public example: before keying, set `bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"` (and `"LINEAR"` before keying cameras).

Cycles for this look:

```python
cy = scene.cycles
cy.samples = 100; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.025
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.volume_bounces = 0
cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6.0
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "Medium High Contrast"   # "AgX - Medium High Contrast" in 4.x
scene.render.use_persistent_data = True
```

Compositor on Blender 5.x (it moved to `scene.compositing_node_group`; the old `scene.node_tree` is gone; glare and lens distortion are configured through node *inputs*): Glare Bloom (threshold 0.85, strength 0.38, size 0.6) -> Glare Streaks (threshold 1.4, strength 0.10, 2 rays) -> Lens Distortion (distortion -0.008, dispersion 0.012 gives a light chromatic aberration). For soft, face-friendly bloom use threshold 1.6 and strength 0.12; stronger values put a white veil over everything. Test it in the version you ship: this API changes between releases.

Camera per shot with a marker (so one `.blend` holds the whole edit):

```python
cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); scene.collection.objects.link(cam)
cd = cam.data; cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.002; cd.clip_end = 5
cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.aperture_blades = 7
# key location/rotation for every frame of the shot; point it with to_track_quat("-Z", "Y")
marker = scene.timeline_markers.new(name, frame=f0); marker.camera = cam
```

Resting pose of a loose part: measure its world bounding box in the target orientation and translate so the lowest point is exactly on the surface.

Hand-held shake 0.00012 m (0.00004–0.00006 in close-ups); a jolt on a real impact only: `amp * exp(-(f-f0)/3) * sin((f-f0)*2.2)` on z with amp 0.0012.

Cloud notes: a CPU-only box can build scenes (seconds) but not render finals. Official download hosts may be blocked behind a proxy: mirror the parts library and use `pip install bpy` for Blender.

## Common mistakes

- Creating the scene (which empties Blender) after importing.
- Keying world transforms on a parented object: unparent first (keep the world matrix) and update the view layer.
- Forgetting rotation mode: set `rotation_mode = "QUATERNION"` before keying quaternions on non-figure parts.
- Calling the twos pass before everything is keyed, or calling it twice.
- Packing images at save: textures must exist on disk when you save.
- Importing a camera module twice in one process: its shot list is module-global.
- Atlas columns and rows passed to the decal and keying functions must match the PNG.
- Fog: world volume density 0.4 or more fogs the image (0.2 shows beams without fog); dust particles only show with a volume.
