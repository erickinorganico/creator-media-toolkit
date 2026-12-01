"""Self-test for grip_follow.py: a prop follows a moving hand, a bag hangs and swings, a release drops cleanly.

    python grip_selftest.py /path/to/brickfilm-kit        # needs the bpy module, or: blender -b -P grip_selftest.py -- /path/to/brickfilm-kit
"""
import math
import sys

kit = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]
sys.path.insert(0, kit)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from grip_follow import Grip  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
bpy.ops.object.empty_add(location=(0, 0, 0.1)); hand = bpy.context.object; hand.name = "Hand"
bpy.ops.mesh.primitive_cube_add(size=0.01, location=(0.05, 0.02, 0.0)); prop = bpy.context.object; prop.name = "Prop"
bpy.ops.mesh.primitive_cube_add(size=0.01, location=(0.0, 0.3, 0.1)); bag = bpy.context.object; bag.name = "Bag"
grab = Grip(prop, hand, 11, settle_frames=4, local_pos=(0, 0, -0.003), release_frame=41, surface_z=0.0, fall_frames=6)
hang = Grip(bag, hand, 11, settle_frames=4, local_pos=(0, 0, -0.01), hang=True, hang_axis=(0, 1, 0))
for f in range(1, 61, 2):
    hand.location = (0.0, 0.0, 0.1 + 0.001 * f)
    hand.rotation_euler = (0, math.radians(2 * min(f, 31)), 0)
    hand.keyframe_insert("location", frame=f); hand.keyframe_insert("rotation_euler", frame=f)
    grab.update(f); hang.update(f)

scene = bpy.context.scene
def at(f):
    scene.frame_set(f); bpy.context.view_layer.update()

at(11); assert (prop.matrix_world.translation - Vector((0.05, 0.02, 0.0))).length < 1e-9, "grab must start where the prop was"
for f in (21, 31):
    at(f); want = hand.matrix_world @ Vector((0, 0, -0.003))
    assert (prop.matrix_world.translation - want).length < 1e-9, f"prop not in the hand at {f}"
at(39); a = prop.matrix_world.translation.copy(); at(41); b = prop.matrix_world.translation.copy()
assert (b - a).length < 1e-9, "no jump at release"
at(55); assert abs(prop.matrix_world.translation.z - 0.005) < 1e-6, "prop rests on the surface"
at(59); down = (bag.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
assert math.degrees(math.acos(-down.z)) < 3, "hanging bag settles to vertical"
print("grip_follow self-test: OK")
