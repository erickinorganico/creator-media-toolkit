"""Lay out a brick-built street from building collections, as instances, in three depth tiers.

Runs in Blender (module `bpy` or `blender -b`).  Import it from a scene script:

    from street_instances import measure, place_row, repetition_report
    info = measure(collection)                                 # measure BEFORE excluding the collection
    row = place_row([colA, colB, colC], y=0.40, x_start=-1.0, x_end=1.0, seed=3,
                    front_degrees={"colA": 0, "colB": 90}, scale=1.0, name="front")
    place_row(micro_collections, y=1.20, x_start=-2, x_end=2, seed=5, scale=0.5, name="micro")
    print(repetition_report(row))

    python street_instances.py --demo OUTPUT_DIR               # builds a synthetic street and renders one frame

Rules baked in (all learned the hard way):
  * buildings are COLLECTION INSTANCES, never copies: a street of 20 buildings costs the memory of 5;
  * the footprint is measured before the source collections are excluded from the view layer, because
    excluded objects stop updating `matrix_world`;
  * a model has no standard front: pass the measured rotation per source (`front_degrees`), and measure
    each new model the same way (look at it from four sides, pick the facade);
  * no building repeats next to itself and none is used more than `max_repeats` times in a row of N;
  * the step along the street is the width of a 32-stud module (0.256 m at 8 mm per stud) by default.
"""
import math
import random
import sys
from collections import Counter

try:
    import bpy
    from mathutils import Vector
except ImportError:                                             # allows --help without Blender
    bpy = None

MODULE = 32 * 0.008                                             # metres


def measure(collection):
    """World-space bounding box of a collection: dict(center=(x, y, z), size=(w, d, h), min_z=...)."""
    bpy.context.view_layer.update()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for obj in collection.all_objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    if lo[0] > hi[0]:
        raise ValueError(f"collection {collection.name} has no mesh objects")
    return {"center": tuple((a + b) / 2 for a, b in zip(lo, hi)), "size": tuple(b - a for a, b in zip(lo, hi)),
            "min_z": lo[2]}


def place_row(collections, y, x_start, x_end, seed=1, step=MODULE, scale=1.0, front_degrees=None,
              jitter=0.0, name="row", parent_collection=None, max_repeats=2):
    """Place instances along x at depth y.  Returns a list of dicts (name, source, x)."""
    rng = random.Random(seed)
    front_degrees = front_degrees or {}
    infos = {c.name: measure(c) for c in collections}
    scene_col = parent_collection or bpy.context.scene.collection
    placed, last, run = [], None, 0
    x = x_start
    while x <= x_end + 1e-9:
        choices = [c for c in collections if c.name != last or len(collections) == 1]
        if last is not None and run >= max_repeats:
            choices = [c for c in choices if c.name != last]
        src = rng.choice(choices)
        run = run + 1 if src.name == last else 1
        last = src.name
        info = infos[src.name]
        inst = bpy.data.objects.new(f"{name} {len(placed):02d} {src.name}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = src
        rot = math.radians(front_degrees.get(src.name, 0.0))
        inst.rotation_euler = (0, 0, rot)
        inst.scale = (scale, scale, scale)
        cx, cy, cz = info["center"]
        # put the footprint centre of the source at the slot, resting on z = 0
        c = Vector((cx, cy, 0.0)) * scale
        c.rotate(inst.rotation_euler)
        inst.location = Vector((x + rng.uniform(-jitter, jitter), y, -info["min_z"] * scale)) - Vector((c.x, c.y, 0))
        scene_col.objects.link(inst)
        placed.append({"name": inst.name, "source": src.name, "x": round(x, 4), "width": info["size"][0] * scale})
        x += max(step * scale, info["size"][0] * scale * 0.98)
    return placed


def repetition_report(placed):
    """Counts per source and the longest run of the same silhouette (adjacent repeats read as a pattern)."""
    counts = Counter(p["source"] for p in placed)
    longest, run, prev = 0, 0, None
    for p in placed:
        run = run + 1 if p["source"] == prev else 1
        prev = p["source"]
        longest = max(longest, run)
    return {"buildings": len(placed), "per_source": dict(counts), "longest_adjacent_run": longest}


def _demo(out):
    import os
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    palette = [(0.55, 0.12, 0.10), (0.75, 0.62, 0.30), (0.15, 0.35, 0.45), (0.65, 0.65, 0.60), (0.30, 0.22, 0.15)]
    sources = []
    for i, (w, h) in enumerate([(0.256, 0.30), (0.256, 0.42), (0.256, 0.24), (0.256, 0.55), (0.256, 0.36)]):
        col = bpy.data.collections.new(f"Building {chr(65 + i)}")
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, h / 2))
        body = bpy.context.object
        body.dimensions = (w, 0.20, h)
        bpy.ops.object.transform_apply(scale=True)
        mat = bpy.data.materials.new(f"m{i}")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*palette[i], 1)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
        body.data.materials.append(mat)
        for r in range(int(h / 0.08) - 1):
            for c in range(3):
                bpy.ops.mesh.primitive_cube_add(size=1, location=((c - 1) * 0.07, -0.101, 0.07 + r * 0.08))
                win = bpy.context.object
                win.dimensions = (0.04, 0.004, 0.05)
                bpy.ops.object.transform_apply(scale=True)
                wm = bpy.data.materials.new("win")
                wm.use_nodes = True
                wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.03, 0.05, 1)
                win.data.materials.append(wm)
                for o in (win,):
                    col.objects.link(o)
                    bpy.context.scene.collection.objects.unlink(o)
        col.objects.link(body)
        bpy.context.scene.collection.objects.unlink(body)
        scene.collection.children.link(col)
        sources.append(col)
    front = place_row(sources, y=0.0, x_start=-0.9, x_end=0.9, seed=4, name="front")
    mid = place_row(sources, y=0.45, x_start=-1.2, x_end=1.2, seed=9, scale=0.8, name="middle")
    micro = place_row(sources, y=1.10, x_start=-2.0, x_end=2.0, seed=2, scale=0.4, name="micro")
    for c in sources:                                           # now exclude the sources: only instances render
        bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    print("front", repetition_report(front))
    print("middle", repetition_report(mid))
    print("micro", repetition_report(micro))
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0.6, 0))
    ground = bpy.context.object
    gm = bpy.data.materials.new("ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.04, 0.05, 1)
    ground.data.materials.append(gm)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_width = 35, 36
    cam.location = (0.0, -1.5, 0.20)
    cam.rotation_euler = (math.radians(87), 0, 0)
    scene.camera = cam
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 1.5
    cam.data.dof.aperture_fstop = 8
    for name, loc, energy, color in (("Key", (-0.6, -0.6, 0.6), 4.0, (1, 0.85, 0.7)), ("Back", (0.8, 1.2, 0.8), 6.0, (0.4, 0.6, 1.0))):
        d = bpy.data.lights.new(name, "AREA"); d.energy, d.color, d.size = energy, color, 0.3
        o = bpy.data.objects.new(name, d); o.location = loc
        scene.collection.objects.link(o)
        direction = Vector((0, 0.3, 0.15)) - o.location
        o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.device = 16, "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.012, 0.02, 1)
    os.makedirs(out, exist_ok=True)
    scene.render.filepath = os.path.join(out, "street.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", scene.render.filepath)


if __name__ == "__main__":
    if "--demo" in sys.argv:
        _demo(sys.argv[sys.argv.index("--demo") + 1])
    else:
        print(__doc__)
