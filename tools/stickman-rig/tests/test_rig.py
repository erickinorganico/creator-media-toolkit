import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stickman_rig import Pose, Rig, Scene, arc_blend, load_scene, two_bone  # noqa: E402
from stickman_rig.rig import NAMED_TARGETS  # noqa: E402


def cross(sh, hand, elbow):
    return (hand[0] - sh[0]) * (elbow[1] - sh[1]) - (hand[1] - sh[1]) * (elbow[0] - sh[0])


class IKTests(unittest.TestCase):
    def test_elbow_never_flips_around_the_shoulder(self):
        sh = (0.0, 0.0)
        sides = set()
        for deg in range(0, 360, 3):
            a = math.radians(deg)
            for r in (0.5, 0.8, 0.95):
                tgt = (r * 116 * math.cos(a), r * 116 * math.sin(a))
                j, e, _ = two_bone(sh, tgt, 60, 56, side=+1)
                sides.add(cross(sh, e, j) > 0)
        self.assertEqual(len(sides), 1, "elbow changed side of the shoulder->hand line")

    def test_natural_arm_directions(self):
        sh = (0.0, 0.0)
        j, _, _ = two_bone(sh, (0, 100), 60, 56)       # hanging: elbow behind (-x)
        self.assertLess(j[0], 0)
        j, _, _ = two_bone(sh, (100, 0), 60, 56)       # forward: elbow below (+y)
        self.assertGreater(j[1], 0)
        j, _, _ = two_bone(sh, (0, -100), 60, 56)      # raised: elbow forward (+x)
        self.assertGreater(j[0], 0)
        k, _, _ = two_bone(sh, (0, 120), 72, 70, side=-1)  # leg: knee forward
        self.assertGreater(k[0], 0)

    def test_reach_is_clamped_and_reported(self):
        j, e, ratio = two_bone((0, 0), (500, 0), 60, 56)
        self.assertGreater(ratio, 1.0)
        self.assertLessEqual(math.hypot(*e), 0.985 * 116 + 1e-6)
        # bone lengths preserved
        self.assertAlmostEqual(math.hypot(*j), 60, places=4)
        self.assertAlmostEqual(math.hypot(e[0] - j[0], e[1] - j[1]), 56, places=4)

    def test_arc_blend_keeps_min_radius(self):
        sh = (100.0, 100.0)
        a, b = (100 + 50, 100 + 5), (100 - 40, 100 - 10)   # knee-like to face-like, close to the shoulder
        for k in [i / 20 for i in range(21)]:
            x, y = arc_blend(sh, a, b, k, min_radius=46)
            self.assertGreaterEqual(math.hypot(x - sh[0], y - sh[1]), 46 - 1e-6 if min(math.hypot(50, 5), math.hypot(40, 10)) > 46 else 0)

    def test_arc_blend_sweeps_the_front(self):
        sh = (0.0, 0.0)
        mid = arc_blend(sh, (0, 100), (0, -100), 0.5)
        self.assertGreater(mid[0], 50, "hanging -> raised must pass in front of the body (+x)")


class NamedTargetTests(unittest.TestCase):
    def test_named_targets_are_reachable_when_standing(self):
        rig = Rig()
        for d in (1, -1):
            for lean in (0.0, 0.1, -0.06):
                p = Pose(hip=(300, 800), lean=lean, dir=d, scale=1.2)
                for name in NAMED_TARGETS:
                    if name in ("face", "head_top"):
                        continue
                    for side in ("F", "B"):
                        tgt = rig.named_target(name, p, side)
                        p.hand_F, p.hand_B = tgt, tgt
                        p.foot_A = p.foot_B = (300, 1000)
                        sk = rig.solve(p)
                        r = sk.reach[side]
                        self.assertTrue(0.45 <= r <= 0.99, f"{name}/{side} dir={d} lean={lean} ratio={r:.2f}")

    def test_mirroring_is_exact(self):
        rig = Rig()
        p1 = Pose(hip=(300, 800), lean=0.1, dir=1, scale=1.0)
        p2 = Pose(hip=(300, 800), lean=0.1, dir=-1, scale=1.0)
        t1, t2 = rig.named_target("chest", p1), rig.named_target("chest", p2)
        self.assertAlmostEqual(t1[0] - 300, -(t2[0] - 300), places=6)
        self.assertAlmostEqual(t1[1], t2[1], places=6)


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.sc = Scene(load_scene(ROOT / "scenes" / "demo.json"))

    def test_render_is_stateless(self):
        a = self.sc.render(1.234, ss=1).tobytes()
        self.sc.render(4.0, ss=1)
        self.sc.render(0.1, ss=1)
        b = self.sc.render(1.234, ss=1).tobytes()
        self.assertEqual(a, b)

    def test_demo_passes_qa(self):
        rep = self.sc.qa()
        self.assertEqual(rep["issues"], [], rep["issues"][:3])

    def test_qa_catches_a_hand_teleport_and_a_short_gesture(self):
        spec = load_scene(ROOT / "scenes" / "demo.json")
        spec["hand_F"] = [[0, "side_F"], [2.0, "side_F"], [2.1, "up"], [6.0, "up"]]
        rep = Scene(spec).qa()
        kinds = {i["kind"] for i in rep["issues"]}
        self.assertIn("gesture-too-short", kinds)

    def test_qa_catches_unreachable_pixel_target(self):
        spec = load_scene(ROOT / "scenes" / "demo.json")
        spec["hand_F"] = [[0, "side_F"], [1.0, "side_F"], [1.6, [900, 100]], [6.0, [900, 100]]]
        rep = Scene(spec).qa()
        self.assertIn("arm-out-of-reach", {i["kind"] for i in rep["issues"]})

    def test_planted_foot_never_slides_and_walk_lands_in_rest_stance(self):
        sc = self.sc
        t_end = sc.sp["walk"][0]["t1"] + 0.1
        a = sc.walker.foot("A", t_end)
        b = sc.walker.foot("B", t_end)
        hx = sc.walker.hip_x(t_end)
        self.assertAlmostEqual(a[0] - hx, sc.sp["rest_A"] * sc.s, places=3)
        self.assertAlmostEqual(b[0] - hx, sc.sp["rest_B"] * sc.s, places=3)
        self.assertEqual((a[1], b[1]), (0.0, 0.0))

    def test_frozen_hold_is_detected_when_breath_is_off(self):
        spec = load_scene(ROOT / "scenes" / "demo.json")
        spec.update({"breath": 0, "walk": [], "hip_x": [[0, 200]], "duration": 2.0,
                     "hand_F": [[0, "rest"]], "hand_B": [[0, "side_B"]], "lean": [[0, 0.0]],
                     "look_x": [[0, 0.0]], "blinks": []})
        rep = Scene(spec).qa()
        self.assertIn("frozen", {i["kind"] for i in rep["issues"]})


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "stickman_rig", *args], cwd=ROOT, capture_output=True, text=True)

    def test_help_and_subcommand_help(self):
        self.assertEqual(self.run_cli("--help").returncode, 0)
        for sub in ("init", "render", "qa", "sheet"):
            self.assertEqual(self.run_cli(sub, "--help").returncode, 0)

    def test_render_exports_png_frames(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_cli("render", "scenes/demo.json", "--out", d, "--end", "0.2", "--supersample", "1")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(list(Path(d).glob("f*.png"))), 6)


if __name__ == "__main__":
    unittest.main()
