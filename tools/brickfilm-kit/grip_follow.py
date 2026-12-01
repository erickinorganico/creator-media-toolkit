"""Make a prop follow a hand without constraints, with a clean grab, an optional hang and a clean release.

Runs inside Blender (the `bpy` module or `blender -b`).  Import it from your scene script:

    import sys; sys.path.insert(0, "path/to/brickfilm-kit")
    from grip_follow import Grip, export_registry

    g = Grip(prop, hand, grab_frame=11, settle_frames=4,
             local_pos=(0, 0, -0.0032), local_euler=(0, 0, 0),    # where the prop sits in the hand's space
             release_frame=41, surface_z=0.0)                      # drops onto the surface at frame 41
    for f in range(1, LAST + 1, 2):
        pose_everything(f)                      # key the arms, hands, body for frame f
        g.update(f)                             # keys the prop for frame f (call AFTER the hand is posed)
    export_registry("grips.json")               # intentional contacts, for intersection_qa.py --ignore-file

What it does
  * The grab starts from the prop's pose at grab_frame and eases to the target pose in the hand over
    `settle_frames` frames (no jump); after that the prop's world matrix is hand.matrix_world @ local.
  * hang=True: the prop turns freely about `hang_axis` (a local axis of the hand, the bar through the hole)
    so that `hang_down` (a local axis of the prop) points to world -Z, driven by a damped spring (a bag on its
    handle swings and settles instead of snapping to vertical).
  * release_frame / surface_z: from the release frame on the prop keeps its last followed pose, then falls
    to surface_z over `fall_frames` frames (accelerating) and stays there, lying flat if flat=True.
    Pass them to the constructor, before the frame loop.
  * No constraints: every key is explicit, so the result is identical in a render farm.

Everything is in metres; the hand is any object whose origin is the point where the prop is held
(a C-shaped hand piece has its hole near (0, 0, -3.2 mm) in the piece's own space).
"""
import json
import math

try:
    import bpy
    from mathutils import Euler, Matrix, Vector
except ImportError:                       # lets `--help` print this text outside Blender
    bpy = None

REGISTRY = []


def _ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


class Grip:
    def __init__(self, prop, hand, grab_frame, settle_frames=4, local_pos=(0, 0, 0), local_euler=(0, 0, 0),
                 hang=False, hang_axis=(0, 1, 0), hang_down=(0, 0, -1), stiffness=90.0, damping=7.0,
                 release_frame=None, surface_z=None, fall_frames=6, flat=True, fps=24):
        self.prop, self.hand = prop, hand
        self.grab_frame, self.settle = grab_frame, max(1, settle_frames)
        self.target = Matrix.Translation(Vector(local_pos)) @ Euler(local_euler).to_matrix().to_4x4()
        self.hang, self.axis, self.down = hang, Vector(hang_axis).normalized(), Vector(hang_down).normalized()
        self.k, self.c, self.fps = stiffness, damping, fps
        self.start_matrix = None              # prop world matrix when the grab starts
        self.release_frame = release_frame
        self.surface_z, self.fall, self.flat = surface_z, fall_frames, flat
        self.released = False
        self.last_world = None
        self.theta = None                     # spring state: angle about the hang axis, and its speed
        self.omega = 0.0
        self.last_f = None
        self.first_frame = grab_frame
        self.last_followed = grab_frame
        prop.rotation_mode = "XYZ"
        REGISTRY.append(self)

    def _ideal_angle(self, hand_world):
        """Angle about the hand's bar axis that points the prop's `down` axis toward world -Z (0 = as held)."""
        axis_w = (hand_world.to_3x3() @ self.axis).normalized()
        base = (hand_world.to_3x3() @ self.target.to_3x3() @ self.down).normalized()
        b = base - axis_w * base.dot(axis_w)
        d = Vector((0, 0, -1)) - axis_w * Vector((0, 0, -1)).dot(axis_w)
        if b.length < 1e-6 or d.length < 1e-6:
            return 0.0, axis_w
        b.normalize()
        d.normalize()
        return math.atan2(axis_w.dot(b.cross(d)), b.dot(d)), axis_w

    def world_at(self, f):
        bpy.context.view_layer.update()
        hw = self.hand.matrix_world.copy()
        goal = hw @ self.target
        if not self.hang:
            return goal
        ideal, axis_w = self._ideal_angle(hw)
        if self.theta is None:
            self.theta, self.omega = ideal, 0.0
        else:
            dt = max(1, f - self.last_f) / self.fps
            steps = 8
            for _ in range(steps):                       # damped spring toward the ideal angle
                h = dt / steps
                self.omega += (-self.k * (self.theta - ideal) - self.c * self.omega) * h
                self.theta += self.omega * h
        self.last_f = f
        loc = goal.translation.copy()
        rot = Matrix.Rotation(self.theta, 4, axis_w)
        return Matrix.Translation(loc) @ rot @ Matrix.Translation(-loc) @ goal

    def update(self, f):
        """Key the prop for frame f (the hand must already be posed for f)."""
        if f < self.grab_frame:
            return
        if self.release_frame is not None and f >= self.release_frame:
            if not self.released:
                self._do_release()
            return
        goal = self.world_at(f)
        if self.start_matrix is None:
            self.start_matrix = self.prop.matrix_world.copy()
        t = _ease((f - self.grab_frame) / self.settle)
        m = self.start_matrix.lerp(goal, t) if t < 1.0 else goal
        self._key(m, f)
        self.last_followed = f
        self.last_world = m

    def _key(self, m, f):
        self.prop.matrix_world = m
        self.prop.keyframe_insert("location", frame=f)
        self.prop.keyframe_insert("rotation_euler", frame=f)

    def _do_release(self):
        """Hold the last followed pose, then (optionally) fall to the surface."""
        self.released = True
        f0 = self.release_frame
        m0 = self.last_world
        if m0 is None:
            return
        self._key(m0, f0)
        if self.surface_z is None:
            return
        loc, rot = m0.translation.copy(), m0.to_euler()
        end = loc.copy()
        end.z = self.surface_z + self.prop.dimensions.z / 2
        rot_end = rot.copy()
        if self.flat:
            rot_end.x = rot_end.y = 0.0
        for i in range(2, self.fall + 1, 2):
            t = i / max(1, self.fall)
            p = loc.lerp(end, t * t)                              # gravity: slow, then fast
            self.prop.location = p
            self.prop.rotation_euler = (rot.x + (rot_end.x - rot.x) * t, rot.y + (rot_end.y - rot.y) * t, rot.z)
            self.prop.keyframe_insert("location", frame=f0 + i)
            self.prop.keyframe_insert("rotation_euler", frame=f0 + i)


def export_registry(path):
    """Write the intentional contacts so a QA pass can ignore them."""
    data = [{"prop": g.prop.name, "hand": g.hand.name, "from": g.grab_frame,
             "to": g.release_frame if g.release_frame is not None else g.last_followed} for g in REGISTRY]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    return data


if __name__ == "__main__":
    print(__doc__)
