"""Create an original brickfilm scene in Blender, light it, shoot it with four miniature cameras and render it.

What this example demonstrates (see ../../../skills/lego-3d-animation/SKILL.md):

* real miniature scale: 1 scene unit = 3 studs = 24 mm, Blender units are metres;
* animation on twos (poses change on odd frames only, constant interpolation) at 24 fps;
* four perspective cameras (35-50 mm) with depth of field computed for the sharp zone you need;
* cuts that land while something is moving (a step, a sliding plate), not on a held pose;
* plastic-like materials, one hard key light, a cool fill, a coloured back light and bokeh lights;
* an assembly beat (the bridge slides in, drops onto the platforms and bounces) with its sound cues exported
  to cues.json, so the soundtrack is built from the animation and not guessed.

Run (Blender 4.2+; developed against 5.x):

    blender --background --factory-startup --python scene.py -- OUTPUT_DIR [--quality draft|standard|final] [--engine CYCLES|EEVEE]
                                                               [--frames 1,121,241,361] [--no-render]

--quality draft     = 640x268,   8 samples (a few seconds per frame on a laptop CPU; look-dev)
--quality standard  = 1280x536, 32 samples
--quality final     = 1920x804, 100 samples (use a GPU)
--frames         = render only these frames into OUTPUT_DIR/review (look-dev contact sheet)
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

U = 0.024                      # metres per scene unit: one unit is three 8 mm studs
FPS = 24
LAST = 480                     # 20 s at 24 fps; poses are keyed on the 240 odd frames only (twos)
BRIDGE_REST_Z = -0.59         # plate lying on the table behind the set (table top is at z = -0.70)
BRIDGE_HOVER_Z = 0.35         # height while it glides over the platforms
WAIT_X = -2.25                # where the courier stops at the edge
CUTS = (1, 121, 241, 361)     # camera markers = the four 5-second beats; every cut lands on motion (see TIMELINE)

# ---- timeline (frames at 24 fps; all odd so that every event lands on a keyed pose) -------------------------
TIMELINE = {
    "walk_in": (1, 129),       # courier walks to the edge; the cut at 121 happens mid-step
    "look_down": (145, 169),   # head tips down to the gap
    "hear": (201, 221),        # head turns toward the sound of the bridge
    "slide": (225, 305),       # bridge rises and glides in (the cut at 241 happens mid-slide)
    "seat": 313,               # bridge drops on the platforms: click + bounce
    "ready": (325, 341),       # courier leans in and looks forward (anticipation before the crossing)
    "cross": (341, 453),       # crossing (the cut at 361 happens mid-step)
    "relief": (461, 477),      # hop and nod on the far platform, then hold
}


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def clamp01(u):
    return max(0.0, min(1.0, u))


# ---- materials ------------------------------------------------------------------------------
_materials = {}


def plastic(color, rough=0.28):
    key = (color, rough)
    if key not in _materials:
        m = bpy.data.materials.new("plastic")
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = rough
        for name, value in (("Coat Weight", 0.25), ("Coat Roughness", 0.1)):  # glossy molded-plastic skin
            if name in bsdf.inputs:
                bsdf.inputs[name].default_value = value
        m.diffuse_color = (*color, 1)
        _materials[key] = m
    return _materials[key]


def glow(color, strength):
    m = bpy.data.materials.new("bokeh")
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1)
    emit.inputs["Strength"].default_value = strength
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(emit.outputs[0], out.inputs[0])
    return m


# ---- geometry helpers (all sizes in scene units; converted to metres here) -----------------------------
def box(name, location, size, color, parent=None, bevel=0.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[v * U for v in location])
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = [v * U for v in size]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(plastic(color))
    mod = obj.modifiers.new("Molded edges", "BEVEL")
    mod.width = bevel * U
    mod.segments = 2
    if parent is not None:
        link(obj, parent)
    return obj


def stud(name, location, color, parent=None, radius=0.19, depth=0.13):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius * U, depth=depth * U,
                                        location=[v * U for v in location])
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(plastic(color))
    if parent is not None:
        link(obj, parent)
    return obj


def pivot(name, location, parent=None):
    bpy.ops.object.empty_add(type="PLAIN_AXES", radius=0.002, location=[v * U for v in location])
    obj = bpy.context.object
    obj.name = name
    if parent is not None:
        link(obj, parent)
    return obj


def link(child, parent):
    """Parent without moving the child in the world."""
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = world


# ---- keyframing ------------------------------------------------------------------------------
def key_interpolation(kind):
    """New keys use this interpolation: CONSTANT for objects on twos, LINEAR for cameras."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = kind


def key(obj, frame, **channels):
    """Set channels (location=, rotation=, in scene units / radians) and key them at one frame."""
    if "location" in channels:
        obj.location = Vector(channels["location"]) * U
        obj.keyframe_insert("location", frame=frame)
    if "rotation" in channels:
        obj.rotation_euler = Euler(channels["rotation"])
        obj.keyframe_insert("rotation_euler", frame=frame)


# ---- scene ---------------------------------------------------------------------------------------
PALETTE = {
    "floor": (0.025, 0.035, 0.055),
    "teal": (0.05, 0.30, 0.33),
    "teal_light": (0.10, 0.45, 0.46),
    "bridge": (0.85, 0.50, 0.10),
    "bridge_stud": (0.95, 0.62, 0.18),
    "coat": (0.78, 0.12, 0.07),
    "skin": (0.95, 0.62, 0.20),
    "cap": (0.06, 0.12, 0.30),
    "boot": (0.04, 0.05, 0.08),
    "parcel": (0.62, 0.38, 0.17),
    "eye": (0.01, 0.01, 0.01),
}


def build_set():
    box("Table", (0, 0, -0.80), (60, 60, 0.20), PALETTE["floor"], bevel=0)
    bpy.data.objects["Table"].data.materials[0] = plastic(PALETTE["floor"], rough=0.30)  # polished: reflects the lights
    platforms = []
    for side in (-1, 1):
        base = box("Platform", (side * 3.25, 0, -0.36), (3.4, 2.65, 0.72), PALETTE["teal"])
        platforms.append(base)
        for col in range(4):
            for row in range(3):
                stud("Platform stud", (side * 3.25 + (col - 1.5) * 0.68, (row - 1) * 0.81, 0.065),
                     PALETTE["teal_light"], parent=base)
    bridge = box("Bridge", (0, 2.8, BRIDGE_REST_Z), (3.65, 1.0, 0.22), PALETTE["bridge"])
    for i in range(6):
        for side in (-1, 1):   # two rows at the edges, so a boot never lands on a stud
            stud("Bridge stud", ((i - 2.5) * 0.52, 2.8 + side * 0.37, BRIDGE_REST_Z + 0.17), PALETTE["bridge_stud"],
                 parent=bridge, radius=0.12, depth=0.12)
    return platforms, bridge


class Courier:
    """A boxy figure with real pivots: hips, shoulders and neck.  The parcel is parented to the torso."""

    def __init__(self):
        self.root = pivot("Courier rig", (0, 0, 0))   # built at the origin; keys move it
        self.hips = pivot("Hips", (0, 0, 0.62), self.root)
        self.leg = {s: pivot(f"Leg pivot {s}", (0, y, 0.62), self.hips) for s, y in (("L", -0.12), ("R", 0.12))}
        for s, y in (("L", -0.12), ("R", 0.12)):
            box(f"Leg {s}", (0, y, 0.42), (0.26, 0.24, 0.40), PALETTE["cap"], self.leg[s])
            box(f"Boot {s}", (0.06, y, 0.11), (0.40, 0.25, 0.22), PALETTE["boot"], self.leg[s])
        self.torso = box("Torso", (0, 0, 0.895), (0.44, 0.58, 0.55), PALETTE["coat"], self.root)
        self.arm = {s: pivot(f"Shoulder {s}", (0, y, 1.10), self.root) for s, y in (("L", -0.37), ("R", 0.37))}
        for s, y in (("L", -0.37), ("R", 0.37)):
            box(f"Arm {s}", (0, y, 0.88), (0.18, 0.18, 0.48), PALETTE["coat"], self.arm[s])
            box(f"Hand {s}", (0, y, 0.62), (0.16, 0.16, 0.14), PALETTE["skin"], self.arm[s])
        self.neck = pivot("Neck", (0, 0, 1.17), self.root)
        self.head = box("Head", (0, 0, 1.38), (0.44, 0.42, 0.40), PALETTE["skin"], self.neck)
        box("Cap", (0, 0, 1.62), (0.50, 0.46, 0.10), PALETTE["cap"], self.neck)
        box("Cap peak", (0.28, 0, 1.58), (0.16, 0.38, 0.05), PALETTE["cap"], self.neck)
        for y in (-0.11, 0.11):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.035 * U, depth=0.02 * U,
                                                location=[v * U for v in (0.225, y, 1.40)])
            eye = bpy.context.object
            eye.name = "Eye"
            eye.rotation_euler = (0, math.pi / 2, 0)
            eye.data.materials.append(plastic(PALETTE["eye"], 0.2))
            link(eye, self.neck)
        self.parcel = box("Parcel", (0.38, 0.0, 0.88), (0.32, 0.40, 0.32), PALETTE["parcel"], self.torso)
        for y in (-0.06, 0.06):  # tape
            box("Tape", (0.38, y, 0.88), (0.34, 0.03, 0.34), (0.9, 0.85, 0.7), self.parcel, bevel=0)
        self.focus = pivot("Focus target", (0, 0, 1.38), self.root)  # depth of field follows the face


def ground(x):
    """Height of the surface under the feet: stud tops on the platforms, the plate top on the bridge."""
    on_bridge = ease(clamp01((2.35 - abs(x)) / 0.25))     # the step up starts before the toe reaches the plate
    return 0.14 + 0.09 * on_bridge                      # a hair above the stud tops: touching is not overlapping


def stride_amplitude(speed_per_frame, frames_per_contact, leg=0.40):
    """Swing angle (radians) that makes the planted foot travel exactly as far as the body: no foot sliding."""
    return math.asin(min(1.0, speed_per_frame * frames_per_contact / (2 * leg)))


def pose_courier(c, f, steps):
    """Everything about the courier at frame f (called for odd frames only)."""
    x = -4.2
    swing = bob = head_pitch = head_yaw = lean = hop = 0.0

    wa, wb = TIMELINE["walk_in"]
    ca, cb = TIMELINE["cross"]
    phase = None
    if f <= wb:                                           # walk in: a step every 16 frames
        speed = 1.95 / (wb - wa)
        x = -4.2 + speed * (f - wa)
        swing = stride_amplitude(speed, 16) * math.sin(2 * math.pi * (f - wa) / 32.0)
        phase = ("walk", 32, wa)
    elif f < ca:
        x = WAIT_X
    if ca <= f <= cb:                                     # cross: a step every 8 frames
        speed = (4.2 - WAIT_X) / (cb - ca)
        x = WAIT_X + speed * (f - ca)
        swing = stride_amplitude(speed, 8) * math.sin(2 * math.pi * (f - ca) / 16.0)
        phase = ("walk", 16, ca)
    elif f > cb:
        x = 4.2
    if phase:
        _, period, start = phase
        bob = 0.045 * abs(math.sin(2 * math.pi * (f - start) / period))
        if abs(math.sin(2 * math.pi * (f - start) / period)) > 0.98:
            steps.append(f)                               # foot contact: a cue for the sound pass

    a, b = TIMELINE["look_down"]
    if a <= f < TIMELINE["ready"][0]:                     # tips the head down at the gap, then looks up again
        pulse = ease(clamp01((f - a) / (b - a))) * (1 - ease(clamp01((f - TIMELINE["hear"][0] + 16) / 16)))
        head_pitch = math.radians(28) * pulse
    a, b = TIMELINE["hear"]
    if a <= f <= TIMELINE["ready"][1]:                    # turns toward the sound of the bridge
        turn = ease(clamp01((f - a) / (b - a))) * (1 - ease(clamp01((f - TIMELINE["slide"][1]) / 10)))
        head_yaw = math.radians(60) * turn
        if f == a + 2:
            hop = 0.05                                    # a small startled shift of weight
    a, b = TIMELINE["ready"]
    if a <= f <= b:                                       # anticipation before the crossing
        t = ease(clamp01((f - a) / (b - a)))
        lean = -math.radians(7) * t
    a, b = TIMELINE["relief"]
    if f >= a:
        t = clamp01((f - a) / 12)
        hop = 0.14 * math.sin(math.pi * t)
        head_pitch = math.radians(14) * math.sin(math.pi * clamp01((f - a - 12) / 12))

    lift = 0.15 * math.sin(abs(lean)) + 0.004             # leaning about the toes would push the heel into the studs
    key(c.root, f, location=(x, 0, ground(x) + bob + hop + lift), rotation=(0, lean, 0))
    key(c.leg["L"], f, rotation=(0, swing, 0))
    key(c.leg["R"], f, rotation=(0, -swing, 0))
    key(c.arm["L"], f, rotation=(0, -math.radians(55) - 0.15 * swing, 0))   # forearms hug the parcel
    key(c.arm["R"], f, rotation=(0, -math.radians(55) + 0.15 * swing, 0))
    key(c.neck, f, rotation=(0, head_pitch, head_yaw))


def pose_bridge(bridge, f):
    """Rises from the table, glides over the gap, drops onto the platforms and bounces once."""
    a, b = TIMELINE["slide"]
    t = (f - a) / (b - a)
    y = 2.8 * (1 - ease(clamp01((t - 0.2) / 0.8)))                     # glide
    z = BRIDGE_REST_Z + (BRIDGE_HOVER_Z - BRIDGE_REST_Z) * ease(clamp01(t / 0.35))   # rise first
    seat = TIMELINE["seat"]
    if f >= b:
        z = BRIDGE_HOVER_Z
    if f >= seat - 4:
        z = {seat - 4: 0.35, seat - 2: 0.20, seat: 0.115, seat + 2: 0.14}.get(f, 0.115 if f > seat else 0.35)
    key(bridge, f, location=(0, y, z))


# ---- cameras ---------------------------------------------------------------------------------------
def fstop_for_sharp_zone(lens_mm, distance_m, half_depth_m, width_px, tolerance_px=1.6, sensor_mm=36.0):
    """f-stop that keeps +-half_depth_m around the focus plane inside tolerance_px of blur."""
    pixel = tolerance_px * sensor_mm * distance_m / (lens_mm * width_px)
    aperture = pixel * distance_m / half_depth_m
    return max(1.8, min(220.0, lens_mm / (aperture * 1000.0)))


def shake(f, amp=0.00012, speed=0.07):
    return Vector((amp * math.sin(f * speed * 1.3 + 1.1), amp * 0.6 * math.sin(f * speed * 0.9 + 2.3),
                   amp * 0.5 * math.sin(f * speed * 1.7)))


def jolt(f, f0, amp=0.0009):
    return Vector((0, 0, amp * math.exp(-(f - f0) / 3.0) * math.sin((f - f0) * 2.2))) if f >= f0 else Vector()


def make_camera(name, f0, f1, path, lens, half_depth, focus_obj, width_px):
    scene = bpy.context.scene
    data = bpy.data.cameras.new(name)
    data.lens, data.sensor_width = lens, 36
    data.clip_start, data.clip_end = 0.002, 5
    data.dof.use_dof = True
    data.dof.focus_object = focus_obj
    data.dof.aperture_blades = 7                       # polygonal bokeh
    cam = bpy.data.objects.new(name, data)
    scene.collection.objects.link(cam)
    start_pos, _ = path(0.0, f0)
    distance = (Vector(start_pos) - focus_obj.matrix_world.translation).length
    data.dof.aperture_fstop = fstop_for_sharp_zone(lens, distance, half_depth, scene.render.resolution_x)
    key_interpolation("LINEAR")
    for f in range(f0, f1 + 1):
        pos, target = path((f - f0) / max(1, f1 - f0), f)
        pos = Vector(pos) + shake(f)
        cam.location = pos
        cam.rotation_euler = (Vector(target) - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    marker = scene.timeline_markers.new(name, frame=f0)
    marker.camera = cam
    return cam, data.dof.aperture_fstop, distance


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def build_cameras(courier, bridge, width_px):
    P = lambda *v: tuple(c * U for c in v)  # noqa: E731  scene units -> metres
    cams = []
    # 1 Establishing: wide, slow push-in, courier enters
    cams.append(make_camera("Establishing", 1, 120,
                            lambda t, f: (lerp(P(6.5, -12.5, 7.5), P(5.2, -10.4, 6.2), t), P(-0.8, 0, 0.4)),
                            35, 0.07, courier.focus, width_px))
    # 2 Edge: tighter, low, courier stops and looks down
    cams.append(make_camera("Edge", 121, 240,
                            lambda t, f: (lerp(P(-6.5, -9.5, 2.6), P(-5.6, -8.2, 2.3), t), P(-2.0, 0, 0.85)),
                            50, 0.03, courier.focus, width_px))
    # 3 Bridge insert: high, long lens, jolt when the plate seats
    cams.append(make_camera("Bridge insert", 241, 360,
                            lambda t, f: (Vector(lerp(P(2.5, -6.5, 6.5), P(1.8, -6.0, 6.0), t)) + jolt(f, TIMELINE["seat"]), P(-0.3, 0.8, 0.3)),
                            50, 0.04, bridge, width_px))
    # 4 Crossing: wide, pans with the courier
    cams.append(make_camera("Crossing", 361, 480,
                            lambda t, f: (P(7, -12, 6), lerp(P(-1.5, 0, 0.5), P(2.2, 0, 0.5), ease(t))),
                            35, 0.07, courier.focus, width_px))
    return cams


# ---- lights and world ----------------------------------------------------------------------------
def area_light(name, location, target, watts, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.size = watts, color, size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location) * U
    obj.rotation_euler = (Vector(target) * U - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def build_lights_and_world():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Dark room")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.004, 0.006, 0.012, 1)
    bg.inputs["Strength"].default_value = 1.0
    # miniature scale: area lights are tenths of a watt at a few centimetres; more than ~3 W washes colour out
    area_light("Key", (9, -13, 14), (0, 0, 0), 2.6, (1.0, 0.82, 0.62), 0.05)      # hard, warm, from camera-left/high
    area_light("Fill", (-12, -10, 6), (0, 0, 0), 0.7, (0.55, 0.70, 1.0), 0.12)      # weak and cool
    area_light("Back light", (3, 15, 7), (0, 0, 0.5), 1.2, (0.20, 0.55, 1.0), 0.06)  # colour rim that cuts out silhouettes
    rnd = random.Random(7)
    for i in range(36):  # distant emissive discs: they become round bokeh under depth of field
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.004, fill_type="NGON",
                                          location=(rnd.uniform(-0.7, 0.7), 0.95, rnd.uniform(0.02, 0.45)))
        disc = bpy.context.object
        disc.name = "Bokeh light"
        disc.rotation_euler = (math.pi / 2, 0, 0)
        warm = rnd.random() < 0.6
        disc.data.materials.append(glow((1.0, 0.65, 0.25) if warm else (0.4, 0.7, 1.0), rnd.uniform(3, 7)))
        disc.visible_shadow = False


# ---- render settings -------------------------------------------------------------------------------
def configure_render(scene, quality, engine):
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, LAST
    scene.frame_step = 2                                   # animation on twos: render odd frames only
    width, height = {"draft": (640, 268), "standard": (1280, 536), "final": (1920, 804)}[quality]  # 2.39:1 picture
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 100
    if engine.upper().startswith("EEVEE"):
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scene.render.engine = name
                break
            except TypeError:
                continue
        scene.eevee.taa_render_samples = {"draft": 16, "standard": 32, "final": 64}[quality]
    else:
        scene.render.engine = "CYCLES"
        cycles = scene.cycles
        cycles.samples = {"draft": 8, "standard": 32, "final": 100}[quality]
        cycles.use_adaptive_sampling = True
        cycles.adaptive_threshold = 0.025
        cycles.use_denoising = True
        cycles.max_bounces, cycles.diffuse_bounces, cycles.glossy_bounces = 8, 3, 4
        cycles.caustics_reflective = cycles.caustics_refractive = False
        cycles.sample_clamp_indirect = 6.0
        scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    for look in ("Medium High Contrast", "AgX - Medium High Contrast"):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            continue
    scene.render.image_settings.file_format = "PNG"


def main(argv):
    parser = argparse.ArgumentParser(prog="scene.py")
    parser.add_argument("output", type=Path)
    parser.add_argument("--quality", choices=("draft", "standard", "final"), default="draft")
    parser.add_argument("--engine", default="CYCLES", help="CYCLES (default, runs on CPU) or EEVEE (needs a GPU / display driver)")
    parser.add_argument("--frames", help="comma list: render only these frames into OUTPUT/review")
    parser.add_argument("--no-render", action="store_true", help="build and save scene.blend only")
    args = parser.parse_args(argv)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_render(scene, args.quality, args.engine)
    platforms, bridge = build_set()
    courier = Courier()
    build_lights_and_world()
    steps = []
    key_interpolation("CONSTANT")                          # twos: poses hold until the next odd frame
    for f in range(1, LAST + 1, 2):
        pose_courier(courier, f, steps)
        pose_bridge(bridge, f)
    cams = build_cameras(courier, bridge, scene.render.resolution_x)
    scene.camera = cams[0][0]
    for f in CUTS:                                         # markers already created in make_camera; bind and verify
        assert any(m.frame == f for m in scene.timeline_markers), f
    for cam, fstop, distance in cams:
        print(f"camera {cam.name}: {cam.data.lens:.0f} mm, f/{fstop:.1f}, focus at {distance * 100:.1f} cm")

    cues = {"fps": FPS, "twos": True, "steps": sorted(set(steps)),
            "bridge_slide": list(TIMELINE["slide"]), "bridge_seat": TIMELINE["seat"],
            "landing": TIMELINE["relief"][0], "cuts": list(CUTS)}
    (output / "cues.json").write_text(json.dumps(cues, indent=1), encoding="utf-8")
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "scene.blend"))
    if args.no_render:
        return
    if args.frames:
        review = output / "review"
        review.mkdir(exist_ok=True)
        for f in (int(v) for v in args.frames.split(",")):
            scene.frame_set(f)
            scene.render.filepath = str(review / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    (output / "frames").mkdir(exist_ok=True)
    scene.render.filepath = str(output / "frames") + "/"
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
