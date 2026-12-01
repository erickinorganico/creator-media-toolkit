"""Scene = JSON keyframes -> stateless ``render(t)`` -> PNG frames, QA report, contact sheet."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat

from .rig import (Body, Pose, Rig, Walker, arc_blend, clamp, draw_figure, ease_by_name, hexrgb, key, lerp)

DEFAULTS = {
    "canvas": [1080, 1920],
    "fps": 30,
    "duration": 4.0,
    "floor": 1500,
    "background": "#1b2a41",
    "floor_color": "#27395a",
    "figure": {"scale": 1.6, "ink": "#f3efe6", "accent": "#e4007c", "dir": 1, "line": 14},
    "hip_x0": 300,
    "rest_A": 14,      # near foot offset from the hip (scale-1 px, forward)
    "rest_B": -18,     # far foot offset
    "walk": [],
    "hip_x": None,     # optional keys when not walking: [[t, x, ease?], ...]
    "lean": [[0, 0.0]],
    "head_tilt": [[0, 0.0]],
    "crouch": [[0, 0.0]],           # hip drop in scale-1 px
    "hand_F": [[0, "rest"]],
    "hand_B": [[0, "side_B"]],
    "look_x": [[0, 0.0]],
    "look_y": [[0, 0.0]],
    "blinks": [],                   # times of blinks (0.14 s each)
    "breath": 1.0,                  # 0 = off. Idle motion so a held pose is never a frozen frame
}


def load_scene(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    sc = json.loads(json.dumps(DEFAULTS))
    for k, v in data.items():
        if isinstance(v, dict) and isinstance(sc.get(k), dict):
            sc[k].update(v)
        else:
            sc[k] = v
    return sc


class Scene:
    def __init__(self, spec: dict):
        self.sp = spec
        fg = spec["figure"]
        self.body = Body(line=fg.get("line", 14))
        self.rig = Rig(self.body)
        self.s = fg["scale"]
        self.d = fg.get("dir", 1)
        self.W, self.H = spec["canvas"]
        self.fps = spec["fps"]
        self.dur = spec["duration"]
        self.floor = spec["floor"]
        self.walker = Walker(spec["hip_x0"], spec["rest_A"] * self.s, spec["rest_B"] * self.s,
                             spec["walk"], self.d)

    # ---- pose at time t --------------------------------------------------
    def hip_x(self, t):
        sp = self.sp
        if sp["hip_x"] and not sp["walk"]:
            return key(t, sp["hip_x"])
        return self.walker.hip_x(t)

    def _target_world(self, spec, pose, side):
        if isinstance(spec, str):
            return self.rig.named_target(spec, pose, side)
        return (float(spec[0]), float(spec[1]))

    def hand(self, track, pose, side, t):
        """Hand target at time t: arc-blend between the previous and the next key, around the shoulder."""
        if t <= track[0][0]:
            return self._target_world(track[0][1], pose, side)
        neck, up, sF, sB = self.rig.shoulders(pose.hip, pose.lean, pose.dir, pose.scale)
        sh = sF if side == "F" else sB
        for i in range(1, len(track)):
            if t <= track[i][0]:
                a = self._target_world(track[i - 1][1], pose, side)
                b = self._target_world(track[i][1], pose, side)
                name = track[i][2] if len(track[i]) > 2 else "smooth"
                k = ease_by_name(name)((t - track[i - 1][0]) / max(1e-9, track[i][0] - track[i - 1][0]))
                return arc_blend(sh, a, b, k, 46.0 * pose.scale)
        return self._target_world(track[-1][1], pose, side)

    def pose(self, t) -> Pose:
        sp, s, d = self.sp, self.s, self.d
        b = self.body
        hx = self.hip_x(t)
        fa, la = self.walker.foot("A", t)
        fb, lb = self.walker.foot("B", t)
        if sp["hip_x"] and not sp["walk"]:
            fa, fb = hx + d * sp["rest_A"] * s, hx + d * sp["rest_B"] * s
            la = lb = 0.0
        ankle_y = self.floor - b.ankle_h * s
        walking = any(w["t0"] <= t <= w["t1"] for w in sp["walk"])
        bob = 7 * s * (0.5 - 0.5 * math.cos(4 * math.pi * (t * 1.4))) if walking else 0.0
        hip_y = ankle_y - b.leg * s * 0.94 + bob + key(t, sp["crouch"]) * s
        br = sp["breath"]
        p = Pose(hip=(hx, hip_y + br * 1.6 * s * math.sin(2 * math.pi * t / 3.1)),
                 lean=key(t, sp["lean"]) + br * 0.012 * math.sin(2 * math.pi * t / 3.1),
                 head_tilt=key(t, sp["head_tilt"]) + br * 0.025 * math.sin(2 * math.pi * t / 4.3 + 1.0),
                 foot_A=(fa, ankle_y - la), foot_B=(fb, ankle_y - lb), dir=d, scale=s)
        p.look = (key(t, sp["look_x"]), key(t, sp["look_y"]))
        p.blink = max([1 - abs(t - bt - 0.07) / 0.07 for bt in sp["blinks"] if abs(t - bt - 0.07) < 0.07] or [0.0])
        p.hand_F = self.hand(sp["hand_F"], p, "F", t)
        p.hand_B = self.hand(sp["hand_B"], p, "B", t)
        if br:  # tiny hand sway (<= 3 px at scale 1), never enough to move a contact target
            p.hand_F = (p.hand_F[0] + br * 2.0 * s * math.sin(t * 1.9), p.hand_F[1] + br * 2.5 * s * math.sin(t * 1.3 + 2))
            p.hand_B = (p.hand_B[0] + br * 2.0 * s * math.sin(t * 1.5 + 1), p.hand_B[1] + br * 2.5 * s * math.sin(t * 1.7))
        return p

    # ---- rendering ---------------------------------------------------------
    def render(self, t, ss=2) -> Image.Image:
        """Pure function of ``t``. ``ss`` = supersampling for clean edges."""
        sp = self.sp
        W, H = self.W * ss, self.H * ss
        img = Image.new("RGB", (W, H), hexrgb(sp["background"]))
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, self.floor * ss, W, H), fill=hexrgb(sp["floor_color"]))
        p = self.pose(t)
        sk = self.rig.solve(p)
        # contact shadow under the near foot and the hip
        for foot in (sk.ankle_A, sk.ankle_B):
            lift = max(0.0, (self.floor - self.body.ankle_h * self.s) - foot[1])
            a = clamp(1 - lift / (30 * self.s))
            w = 52 * self.s * (0.6 + 0.4 * a)
            c = (foot[0] * ss, self.floor * ss)
            dr.ellipse((c[0] - w * ss, c[1] - 7 * ss * a - 2, c[0] + w * ss, c[1] + 7 * ss * a + 2), fill=(12, 20, 34))
        ink = hexrgb(sp["figure"]["ink"])
        acc = hexrgb(sp["figure"]["accent"]) if sp["figure"].get("accent") else None
        draw_figure(dr, self.rig, p, sk, ink, acc, ss)
        return img.resize((self.W, self.H), Image.LANCZOS) if ss != 1 else img

    # ---- QA ----------------------------------------------------------------
    def qa(self, step=None, thresholds=None):
        """Measure what the eye misses, frame by frame. Thresholds are in scale-1 pixels per frame at 30 fps."""
        th = {"hand_jump": 70.0, "elbow_jump": 55.0, "reach_max": 1.0, "reach_min": 0.45,
              "freeze_diff": 0.12, "freeze_secs": 0.4, "slide": 1.0, "stride_max": 0.45}
        th.update(thresholds or {})
        n = int(round(self.dur * self.fps))
        issues, prev, prevsk, previmg, frozen_start = [], None, None, None, None
        scale_speed = 30.0 / self.fps
        freeze_runs = []
        stats = {"frames": n, "max_hand_px": 0.0, "max_elbow_px": 0.0, "max_arm_ratio": 0.0, "max_leg_ratio": 0.0}
        for i in range(n + 1):
            t = i / self.fps
            p = self.pose(t)
            sk = self.rig.solve(p)
            for side, r in (("F", sk.reach["F"]), ("B", sk.reach["B"])):
                stats["max_arm_ratio"] = max(stats["max_arm_ratio"], r)
                if r > th["reach_max"]:
                    issues.append({"t": round(t, 3), "kind": "arm-out-of-reach", "side": side, "ratio": round(r, 3)})
            for side, r in (("A", sk.reach["A"]), ("B", sk.reach["Bleg"])):
                stats["max_leg_ratio"] = max(stats["max_leg_ratio"], r)
                if r > th["reach_max"]:
                    issues.append({"t": round(t, 3), "kind": "leg-out-of-reach", "foot": side, "ratio": round(r, 3)})
            if prevsk is not None:
                for side, hand, elbow, ph, pe, sh, psh in (
                        ("F", sk.hand_F, sk.elbow_F, prevsk.hand_F, prevsk.elbow_F, sk.shoulder_F, prevsk.shoulder_F),
                        ("B", sk.hand_B, sk.elbow_B, prevsk.hand_B, prevsk.elbow_B, sk.shoulder_B, prevsk.shoulder_B)):
                    # speed relative to the shoulder so walking the whole body is not a "jump"
                    dh = math.hypot((hand[0] - sh[0]) - (ph[0] - psh[0]), (hand[1] - sh[1]) - (ph[1] - psh[1])) / self.s * scale_speed
                    de = math.hypot((elbow[0] - sh[0]) - (pe[0] - psh[0]), (elbow[1] - sh[1]) - (pe[1] - psh[1])) / self.s * scale_speed
                    stats["max_hand_px"] = max(stats["max_hand_px"], dh)
                    stats["max_elbow_px"] = max(stats["max_elbow_px"], de)
                    if dh > th["hand_jump"]:
                        issues.append({"t": round(t, 3), "kind": "hand-jump", "side": side, "px": round(dh, 1)})
                    if de > th["elbow_jump"]:
                        issues.append({"t": round(t, 3), "kind": "elbow-jump", "side": side, "px": round(de, 1)})
                    # elbow flip: the side of the shoulder->hand line must never change
                    def cross(sh_, h_, e_):
                        return (h_[0] - sh_[0]) * (e_[1] - sh_[1]) - (h_[1] - sh_[1]) * (e_[0] - sh_[0])
                    if cross(sh, hand, elbow) * cross(psh, ph, pe) < -1e-6 and math.hypot(hand[0] - sh[0], hand[1] - sh[1]) > 4:
                        issues.append({"t": round(t, 3), "kind": "elbow-flip", "side": side})
                # planted foot must not slide: if the ankle is on the floor line it may not move
                for name, ank, pank in (("A", sk.ankle_A, prevsk.ankle_A), ("B", sk.ankle_B, prevsk.ankle_B)):
                    on_floor = abs(ank[1] - (self.floor - self.body.ankle_h * self.s)) < 0.5 and abs(pank[1] - ank[1]) < 0.5
                    if on_floor and abs(ank[0] - pank[0]) > th["slide"] * self.s:
                        issues.append({"t": round(t, 3), "kind": "foot-slide", "foot": name, "px": round(abs(ank[0] - pank[0]), 2)})
            for name, ank in (("A", sk.ankle_A), ("B", sk.ankle_B)):
                off = abs(ank[0] - p.hip[0]) / (self.body.leg * self.s)
                if off > th["stride_max"]:
                    issues.append({"t": round(t, 3), "kind": "stride-too-long", "foot": name, "ratio": round(off, 2)})
            # freeze detection on a small render (no grain, so this is exact)
            small = self.render(t, ss=1).resize((self.W // 8, self.H // 8)).convert("L")
            if previmg is not None:
                diff = ImageStat.Stat(ImageChops.difference(small, previmg)).mean[0]
                if diff < th["freeze_diff"] * 0.1:
                    frozen_start = i if frozen_start is None else frozen_start
                else:
                    if frozen_start is not None and (i - frozen_start) / self.fps >= th["freeze_secs"]:
                        freeze_runs.append((frozen_start / self.fps, (i - frozen_start) / self.fps))
                    frozen_start = None
            previmg, prevsk = small, sk
        if frozen_start is not None and (n - frozen_start) / self.fps >= th["freeze_secs"]:
            freeze_runs.append((frozen_start / self.fps, (n - frozen_start) / self.fps))
        for t0, ln in freeze_runs:
            issues.append({"t": round(t0, 2), "kind": "frozen", "seconds": round(ln, 2)})
        # short gestures read as jumps: report hand key spacing under 0.5 s
        for tr in ("hand_F", "hand_B"):
            ks = self.sp[tr]
            for a, b in zip(ks, ks[1:]):
                if b[0] - a[0] < 0.5 and a[1] != b[1]:
                    issues.append({"t": a[0], "kind": "gesture-too-short", "track": tr, "seconds": round(b[0] - a[0], 2)})
        return {"stats": {k: round(v, 3) if isinstance(v, float) else v for k, v in stats.items()}, "issues": issues}

    def contact_sheet(self, times, cols=4, width=270):
        ims = [self.render(t).resize((width, int(width * self.H / self.W))) for t in times]
        rows = (len(ims) + cols - 1) // cols
        h = ims[0].size[1]
        sheet = Image.new("RGB", (cols * width, rows * h), (0, 0, 0))
        dr = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(zip(times, ims)):
            x, y = (i % cols) * width, (i // cols) * h
            sheet.paste(im, (x, y))
            dr.rectangle((x, y, x + 62, y + 16), fill=(0, 0, 0))
            dr.text((x + 4, y + 2), f"{t:.2f}s", fill=(255, 255, 255))
        return sheet
