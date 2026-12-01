"""Find meshes that pass through each other over an animation (hands, props, sets, characters).

Runs in Blender or with the `bpy` module.  Objects are grouped by their topmost parent (a figure is one
group, with all its parts), or by the first word of the name with --group-by name ("Bridge stud" ->
Bridge).  Only DIFFERENT groups are tested against each other, using triangle BVH trees in world space,
every N frames.

    blender -b scene.blend -P intersection_qa.py -- --every 4 --report qa.json
    python intersection_qa.py --blend scene.blend --every 4 --ignore Courier:Parcel --report qa.json
    python intersection_qa.py --blend scene.blend --grips grips.json     # skip the contacts you made on purpose

Reading the result: 1-3 overlapping triangle pairs is usually a graze (look at it); dozens is a real
pass-through to fix before rendering.  The report lists, per pair of groups, the frames, the maximum
overlap count and the first frame where it happens.  Exit code 1 when any pair reaches --fail-at
triangle pairs (default 20).

Pieces of the same figure are never compared with each other, so this does NOT see a neck passing
through a face in the same figure: look at close-ups yourself.  Needs Blender 3.x-5.x or the bpy module.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from itertools import combinations


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--blend", help="open this .blend (not needed inside Blender with the file loaded)")
    ap.add_argument("--every", type=int, default=4, help="test every Nth frame")
    ap.add_argument("--frames", help="range A-B (default: scene range)")
    ap.add_argument("--group-by", choices=["root", "name"], default="root",
                    help="root = topmost parent object (default); name = first word of the object name")
    ap.add_argument("--ignore", action="append", default=[], metavar="GROUP:GROUP",
                    help="pair of groups that may touch; repeatable")
    ap.add_argument("--ignore-group", action="append", default=[], help="group never tested (floor, backdrop)")
    ap.add_argument("--grips", help="JSON written by grip_follow.export_registry: prop/hand contacts to ignore")
    ap.add_argument("--min-pairs", type=int, default=1, help="do not report overlaps below this many triangle pairs")
    ap.add_argument("--fail-at", type=int, default=20)
    ap.add_argument("--report", help="write the full report as JSON")
    return ap.parse_args(argv)


def group_of(obj, how):
    if how == "name":
        return re.split(r"[ _.\-]", obj.name, maxsplit=1)[0]
    while obj.parent is not None:
        obj = obj.parent
    return re.split(r"[ _.\-]", obj.name, maxsplit=1)[0]


def main():
    a = parse()
    import bpy
    from mathutils.bvhtree import BVHTree

    if a.blend:
        bpy.ops.wm.open_mainfile(filepath=a.blend)
    scene = bpy.context.scene
    f0, f1 = (int(x) for x in a.frames.split("-")) if a.frames else (scene.frame_start, scene.frame_end)
    ignore = {frozenset(p.split(":")) for p in a.ignore}
    skip_groups = set(a.ignore_group)
    grip_windows = []
    if a.grips:
        for g in json.load(open(a.grips, encoding="utf-8")):
            grip_windows.append((g["prop"], g["from"], g["to"]))
    objects = [o for o in scene.objects if o.type == "MESH" and not o.hide_render]
    groups = defaultdict(list)
    for o in objects:
        g = group_of(o, a.group_by)
        if g not in skip_groups:
            groups[g].append(o)
    print(f"groups: { {k: len(v) for k, v in groups.items()} }")

    result = defaultdict(lambda: {"frames": [], "max": 0, "first": None})
    for f in range(f0, f1 + 1, max(1, a.every)):
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        trees = {}
        for gname, objs in groups.items():
            verts, polys = [], []
            for o in objs:
                if any(w[0] == o.name and w[1] <= f <= w[2] for w in grip_windows):
                    continue
                ev = o.evaluated_get(deps)
                mesh = ev.to_mesh()
                mesh.calc_loop_triangles()
                base = len(verts)
                verts.extend(ev.matrix_world @ v.co for v in mesh.vertices)
                polys.extend(tuple(base + i for i in t.vertices) for t in mesh.loop_triangles)
                ev.to_mesh_clear()
            if polys:
                trees[gname] = BVHTree.FromPolygons(verts, polys)
        for g1, g2 in combinations(sorted(trees), 2):
            if frozenset((g1, g2)) in ignore:
                continue
            n = len(trees[g1].overlap(trees[g2]))
            if n >= a.min_pairs:
                r = result[f"{g1}:{g2}"]
                r["frames"].append(f)
                r["max"] = max(r["max"], n)
                r["first"] = r["first"] if r["first"] is not None else f
    worst = 0
    if not result:
        print("no overlaps found between different groups")
    for pair, r in sorted(result.items(), key=lambda kv: -kv[1]["max"]):
        worst = max(worst, r["max"])
        print(f"{pair:30s} frames={len(r['frames']):3d} first={r['first']} max triangle pairs={r['max']}")
    if a.report:
        json.dump(result, open(a.report, "w"), indent=1)
    return 1 if worst >= a.fail_at else 0


if __name__ == "__main__":
    sys.exit(main())
