"""Create an original brickfilm scene and render its animation in Blender."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def box(name, location, scale, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.color = (*color, 1)
    bevel = obj.modifiers.new("Molded edges", "BEVEL")
    bevel.width = 0.05
    bevel.segments = 2
    return obj


def attach(obj, parent):
    obj.parent = parent
    return obj


def key_x(obj, keys):
    for frame, value in keys:
        obj.location.x = value
        obj.keyframe_insert(data_path="location", index=0, frame=frame)


def camera(name, location, target, scale):
    bpy.ops.object.camera_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = scale
    return obj


def main(output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    box("Backdrop", (0, 0, -0.85), (200, 200, 0.2), (0.10, 0.15, 0.24))
    for side in (-1, 1):
        box("Platform", (side*3.25, 0, -0.33), (3.4, 2.65, 0.72), (0.17, 0.56, 0.58))
        for col in range(4):
            for row in range(3):
                x, y = side*3.25 + (col-1.5)*0.68, (row-1)*0.81
                bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.19, depth=0.13,
                                                   location=(x, y, 0.10))
                bpy.context.object.color = (0.22, 0.64, 0.64, 1)
    bridge = box("Bridge", (0, 2.8, 0.06), (3.65, 1.0, 0.22), (0.92, 0.68, 0.24))
    for i in range(6):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.13, depth=0.12)
        stud = bpy.context.object
        attach(stud, bridge).location = ((i-2.5)*0.52, 0, 0.16)
        stud.color = (0.96, 0.76, 0.34, 1)
    for f, y in [(1, 2.8), (120, 2.8), (170, 0), (240, 0)]:
        bridge.location.y = y
        bridge.keyframe_insert(data_path="location", index=1, frame=f)
    bpy.ops.object.empty_add()
    courier = bpy.context.object
    courier.name = "Courier rig"
    attach(box("Torso", (0, 0, 0.77), (0.54, 0.43, 0.55), (0.88, 0.32, 0.22)), courier)
    attach(box("Head", (0, 0, 1.20), (0.45, 0.42, 0.36), (0.97, 0.75, 0.42)), courier)
    attach(box("Parcel", (0.36, -0.19, 0.76), (0.30, 0.39, 0.32), (0.73, 0.49, 0.28)), courier)
    for y in (-0.14, 0.14):
        attach(box("Boot", (0.05, y, 0.29), (0.38, 0.25, 0.22), (0.18, 0.24, 0.32)), courier)
    key_x(courier, [(1, -4.2), (60, -2), (180, -2), (236, 4.2)])
    for f in range(1, 241, 4):
        moving = f < 60 or 180 < f < 236
        courier.location.z = 0.08 + (0.11 * abs(math.sin(f * math.pi / 8)) if moving else 0)
        courier.keyframe_insert(data_path="location", index=2, frame=f)
    angles = [
        (1, camera("Establishing", (7, -12, 8), (0, 0, 0), 12)),
        (61, camera("Edge", (-5, -8, 4), (-1.4, 0, 0.5), 6)),
        (121, camera("Bridge insert", (3, -5, 7), (0, 0.4, 0), 7)),
        (181, camera("Crossing", (8, -11, 7), (0, 0, 0), 12)),
    ]
    scene.camera = angles[0][1]
    for f, obj in angles:
        scene.timeline_markers.new(obj.name, frame=f).camera = obj
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    scene.render.resolution_percentage = 100
    scene.render.fps = 12
    scene.frame_end = 240
    scene.render.image_settings.file_format = "PNG"
    (output / "frames").mkdir(exist_ok=True)
    scene.render.filepath = "//frames/"
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "scene.blend"))
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
