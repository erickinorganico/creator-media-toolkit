"""Break a figure or model into its pieces on an impact frame: each piece flies to its own floor cell,
bounces twice and comes to rest lying flat, on twos, with the floor measured and no piece below it.

Runs in Blender (`bpy` module or `blender -b`).  From a scene script, after the figure is posed and keyed:

    import sys; sys.path.insert(0, "path/to/brickfilm-kit")
    from break_apart import break_apart
    report = break_apart(figure_root, impact_frame=129, floor_z=0.0, seed=13,
                         cell=(0.018, 0.016), flight_frames=12, hit_from=(-1, 0, 0.3))
    # report["events"] -> [{"frame": 129, "what": "hit"}, {"frame": 129, "what": "break"},
    #                      {"frame": 141, "what": "click", "piece": "Torso"}, ...]  (feed the sound pass)

What it does
  1. poses the scene at `impact_frame` and takes every mesh under `figure_root` (children, recursively);
  2. hides the original meshes from `impact_frame` on (hide_render, CONSTANT) and shows a loose, unparented
     copy of each one, from the same place and orientation, so the figure seems to burst;
  3. gives every piece its own cell on a grid (default 18 mm x 16 mm, +-1 mm of randomness), reached with the
     centre of the piece's box, not with its origin (a brick's origin is not its centre);
  4. flies it on a parabola of `flight_frames` frames (extra height `lift`, `spins` turns), then two bounces
     (4 mm and 1.2 mm), rests it lying flat (the orientation with the lowest box among axis-aligned ones,
     plus a free spin about Z) with its lowest point exactly on `floor_z`;
  5. keys only ODD frames (animation on twos); interpolation is CONSTANT.  For slow motion re-key with a time scale.

Units: metres.  Pieces are the figure's MESH children; keep the figure built from separate objects.
Needs the `bpy` module.  The result is a starting point: look at the frames around the hit, the landing
and the rest (see the skill) and check that nothing leaves the frame before it lands.
"""
import itertools
import math
import random

try:
    import bpy
    from mathutils import Euler, Matrix, Vector
except ImportError:                       # lets `--help` print this text outside Blender
    bpy = None


def _odd(f):
    return f if f % 2 == 1 else f + 1


def _meshes_under(root):
    out = []

    def walk(o):
        if o.type == "MESH":
            out.append(o)
        for c in o.children:
            walk(c)
    walk(root)
    return out


def _local_center(o):
    pts = [Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / len(pts)


def _min_z_after(o, rot, scale):
    """Lowest world z of the object's box when rotated by `rot` (Euler) with its own scale, centre at origin."""
    R = rot.to_matrix().to_4x4() @ Matrix.Diagonal(Vector((*scale, 1.0)))
    lc = _local_center(o)
    return min((R @ (Vector(c) - lc)).z for c in o.bound_box)


def _rest_rotation(o, scale, rng):
    """Axis-aligned orientation with the lowest box (lies flat), plus a random spin about Z."""
    best = None
    for rx, ry in itertools.product((0, 90, 180, 270), repeat=2):
        e = Euler((math.radians(rx), math.radians(ry), 0.0))
        pts = [(e.to_matrix().to_4x4() @ Matrix.Diagonal(Vector((*scale, 1.0)))) @ Vector(c) for c in o.bound_box]
        height = max(p.z for p in pts) - min(p.z for p in pts)
        if best is None or height < best[0] - 1e-9:
            best = (height, e)
    e = best[1]
    e.z = rng.uniform(0, 2 * math.pi)
    return e


def break_apart(figure_root, impact_frame, floor_z=0.0, seed=13, cell=(0.018, 0.016), flight_frames=12,
                lift=0.02, spins=(1, 2), bounces=(0.004, 0.0012), hit_from=(-1, 0, 0), jitter=0.001,
                margin=0.010, keep_hidden=()):
    # margin: kept for callers that check that cells stay inside the camera frame (see the skill)
    scene = bpy.context.scene
    rng = random.Random(seed)
    f_imp = _odd(impact_frame)
    flight = max(4, flight_frames // 2 * 2)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    scene.frame_set(f_imp)
    bpy.context.view_layer.update()
    parts = [o for o in _meshes_under(figure_root) if o.name not in keep_hidden]
    if not parts:
        raise ValueError("no mesh objects under the figure root")
    # world pose of each piece at the impact frame
    start = {o.name: o.matrix_world.copy() for o in parts}
    centre = sum((start[o.name] @ _local_center(o) for o in parts), Vector()) / len(parts)
    hit_dir = Vector(hit_from).normalized() if Vector(hit_from).length > 0 else Vector((-1, 0, 0))
    # grid of cells around the figure centre, pieces nearest the hit go to the cells nearest the hit side
    n = len(parts)
    cols = max(2, math.ceil(math.sqrt(n * 1.3)))
    rows = math.ceil(n / cols)
    cells = []
    for r, c in itertools.product(range(rows), range(cols)):
        x = centre.x + (c - (cols - 1) / 2) * cell[0] + rng.uniform(-jitter, jitter)
        y = centre.y + (r - (rows - 1) / 2) * cell[1] + rng.uniform(-jitter, jitter)
        cells.append(Vector((x, y, 0.0)))
    order = sorted(parts, key=lambda o: (start[o.name] @ _local_center(o) - centre).dot(hit_dir))
    cells.sort(key=lambda p: (p - Vector((centre.x, centre.y, 0))).dot(hit_dir) + rng.uniform(-1e-4, 1e-4))
    cells = cells[:n]
    events = [{"frame": f_imp, "what": "hit"}, {"frame": f_imp, "what": "break"}]
    loose = []
    for o, cellpos in zip(order, cells):
        M = start[o.name]
        loc0, rot0, sc = M.decompose()
        lc = _local_center(o)
        rot_end = _rest_rotation(o, sc, rng)
        # lowest point on the floor: z of the centre = floor - (lowest offset of the rotated box)
        zc = floor_z - _min_z_after(o, rot_end, sc)
        end_centre = Vector((cellpos.x, cellpos.y, zc))
        e0 = rot0.to_euler()
        turns = rng.choice(spins)
        axis = rng.choice((0, 1))                                  # which horizontal axis carries the spin
        spin = list(rot_end)
        spin[axis] = e0[axis] + (rot_end[axis] - e0[axis]) % (2 * math.pi) + 2 * math.pi * turns   # whole turns land on the flat pose
        e1 = Euler(spin)

        piece = o.copy()
        piece.animation_data_clear()
        piece.parent = None
        piece.name = f"Piece {o.name}"
        for col in o.users_collection or [scene.collection]:
            col.objects.link(piece)
        piece.rotation_mode = "XYZ"
        piece.scale = sc
        piece.hide_render = True
        piece.keyframe_insert("hide_render", frame=1)
        piece.hide_render = False
        piece.keyframe_insert("hide_render", frame=f_imp)

        def centre_to_loc(centre_pos, euler):
            R = euler.to_matrix().to_4x4() @ Matrix.Diagonal(Vector((*sc, 1.0)))
            return centre_pos - (R.to_3x3() @ lc)

        c_start = M @ lc
        lift_h = lift * rng.uniform(0.8, 1.3)
        for i in range(0, flight + 1, 2):
            t = i / flight
            pos = c_start.lerp(end_centre, t)
            pos.z = c_start.z + (end_centre.z - c_start.z) * t + 4 * lift_h * t * (1 - t)
            eul = Euler(tuple(e0[k] + (e1[k] - e0[k]) * t for k in range(3)))
            piece.rotation_euler = eul
            piece.location = centre_to_loc(pos, eul)
            piece.keyframe_insert("location", frame=f_imp + i)
            piece.keyframe_insert("rotation_euler", frame=f_imp + i)
        touch = f_imp + flight
        # bounces: up and down with a little change of spin, always back onto the floor
        f = touch
        for h in bounces:
            for k, frac in enumerate((0.5, 1.0)):
                f += 2
                pos = Vector(end_centre)
                pos.z += h * math.sin(math.pi * frac)
                piece.rotation_euler = Euler(tuple(e1))
                piece.location = centre_to_loc(pos, Euler(tuple(e1)))
                piece.keyframe_insert("location", frame=f)
                piece.keyframe_insert("rotation_euler", frame=f)
        loose.append({"piece": o.name, "touch": touch, "still": f})
        events.append({"frame": touch, "what": "click", "piece": o.name})
        events.append({"frame": touch + 4, "what": "click-bounce", "piece": o.name})
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=f_imp)
    events.sort(key=lambda e: e["frame"])
    return {"impact": f_imp, "pieces": loose, "events": events,
            "all_still": max(p["still"] for p in loose), "cells": n}


if __name__ == "__main__":
    print(__doc__)
