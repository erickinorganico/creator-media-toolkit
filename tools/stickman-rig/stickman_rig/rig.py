"""Stateless 2D stick-figure rig: two-bone IK arms and legs, named hand targets,
arc-blended gestures, written walking steps and a Pillow renderer.

Conventions
-----------
* World space is canvas pixels, y grows downward.
* The figure faces +x in its own "local" space. ``dir = -1`` mirrors it.
* ``render(t)`` is a pure function of ``t``: the same time gives the same image.
  Nothing accumulates between frames, so you can render any frame, in any order,
  in parallel, or resume a cut-off render.
* Arms bend with the elbow always on the same side of the shoulder->hand line
  (``n = (-uy, ux)``). Picking "the lowest elbow" is unstable: with a vertical
  arm both solutions tie and the elbow flips between frames.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from PIL import Image, ImageDraw

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, u):
    return a + (b - a) * u


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def back(u, s=1.7):
    """Ease-out with overshoot. Use it only where something should bounce."""
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def linear(u):
    return clamp(u)


EASES = {"smooth": smooth, "lin": linear, "linear": linear, "back": back}


def ease_by_name(name):
    return EASES[name]


def key(t, keys):
    """Piecewise value from ``[[t, value, ease?], ...]``. Ease belongs to the segment that ENDS at that key."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t <= keys[i][0]:
            t0, v0 = keys[i - 1][0], keys[i - 1][1]
            t1, v1 = keys[i][0], keys[i][1]
            name = keys[i][2] if len(keys[i]) > 2 else "smooth"
            return lerp(v0, v1, EASES[name]((t - t0) / max(1e-9, t1 - t0)))
    return keys[-1][1]


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# --------------------------------------------------------------------------
# two-bone IK
# --------------------------------------------------------------------------

MAX_REACH = 0.985   # wrist never goes past 98.5 % of the limb: a fully straight limb reads as stiff
MIN_REACH = 0.18    # avoid the degenerate "hand inside the shoulder" case


def two_bone(root, target, l1, l2, side=+1):
    """Solve a two-bone chain.

    ``side=+1`` puts the joint (elbow) on the left-hand normal ``n = (-uy, ux)`` of the root->target direction
    (in y-down space that is *behind* a hanging arm and *below* an arm held forward: the natural arm).
    ``side=-1`` flips it, which is what a knee wants (knee forward).
    Returns ``(joint, end, ratio)`` where ``ratio`` = distance / (l1 + l2) BEFORE clamping.
    """
    dx, dy = target[0] - root[0], target[1] - root[1]
    dist = math.hypot(dx, dy)
    full = l1 + l2
    ratio = dist / full
    d = clamp(dist, MIN_REACH * full, MAX_REACH * full)
    if dist < 1e-6:
        ux, uy = 0.0, 1.0
    else:
        ux, uy = dx / dist, dy / dist
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    nx, ny = -uy * side, ux * side
    joint = (root[0] + ux * a + nx * h, root[1] + uy * a + ny * h)
    end = (root[0] + ux * d, root[1] + uy * d)
    return joint, end, ratio


# --------------------------------------------------------------------------
# figure geometry
# --------------------------------------------------------------------------


@dataclass
class Body:
    """Body proportions at scale 1 (pixels)."""
    head_r: float = 34.0
    torso: float = 92.0
    upper_arm: float = 60.0
    forearm: float = 56.0
    thigh: float = 72.0
    shin: float = 70.0
    foot: float = 26.0
    line: float = 14.0
    ankle_h: float = 8.0
    shoulder_gap: float = 6.0   # far/near shoulder separation along the torso normal

    @property
    def arm(self):
        return self.upper_arm + self.forearm

    @property
    def leg(self):
        return self.thigh + self.shin


# Named hand targets are offsets expressed as fractions of the arm length L, measured in LOCAL space
# (figure faces +x, y down) from the shoulder, unless the anchor says otherwise. They follow the body
# because they are computed from the current pose, never typed as loose pixel coordinates.
# (anchor, dx, dy) -> reach ratio in the comments is for lean = 0.
NAMED_TARGETS = {
    "side_F": ("shoulder", 0.18, 0.95),    # hangs almost straight, a little away from the body (0.97)
    "side_B": ("shoulder", -0.18, 0.95),   # (0.97)
    "rest": ("shoulder", 0.12, 0.88),      # relaxed, elbow clearly bent (0.89)
    "chest": ("shoulder", 0.55, 0.50),     # (0.74)
    "up": ("shoulder", 0.34, -0.78),       # raised, elbow bent (0.85)
    "forward": ("shoulder", 0.80, 0.10),   # reaching ahead, slightly bent (0.81)
    "waist": ("hip", 0.28, -0.12),         # hand on the hip (anchored at the hip; reach from the shoulder about 0.73)
    "thigh": ("hip", 0.35, 0.02),          # hand on the upper thigh (anchored at the hip; reach about 0.87)
    "face": ("head", 0.95, 0.35),          # hand in front of the face, in units of head radius
    "head_top": ("head", 0.30, -1.35),     # scratching the head, in units of head radius
}


@dataclass
class Pose:
    """Everything that changes over time, in world pixels / radians."""
    hip: tuple = (0.0, 0.0)
    lean: float = 0.0            # torso tilt, radians, positive = forward
    head_tilt: float = 0.0
    hand_F: tuple = (0.0, 0.0)   # near hand target, world px
    hand_B: tuple = (0.0, 0.0)   # far hand target
    foot_A: tuple = (0.0, 0.0)   # near ankle target
    foot_B: tuple = (0.0, 0.0)   # far ankle target
    look: tuple = (0.0, 0.0)     # pupils, each within [-1, 1]
    blink: float = 0.0           # 0 open ... 1 closed
    dir: int = 1
    scale: float = 1.0
    named: dict = field(default_factory=dict)  # name of the current hand targets, for debugging/QA


@dataclass
class Skeleton:
    hip: tuple
    shoulder_F: tuple
    shoulder_B: tuple
    neck: tuple
    head: tuple
    elbow_F: tuple
    hand_F: tuple
    elbow_B: tuple
    hand_B: tuple
    knee_A: tuple
    ankle_A: tuple
    knee_B: tuple
    ankle_B: tuple
    reach: dict   # ratios: F, B (arms), A, B (legs) -> 1.0 means fully stretched


class Rig:
    def __init__(self, body: Body | None = None):
        self.body = body or Body()

    # ---- local <-> world -------------------------------------------------
    @staticmethod
    def to_world(origin, d, s, lx, ly):
        return (origin[0] + d * s * lx, origin[1] + s * ly)

    @staticmethod
    def to_local(origin, d, s, wx, wy):
        return ((wx - origin[0]) * d / s, (wy - origin[1]) / s)

    def torso_frame(self, hip, lean, d, s):
        """Shoulder base and unit 'up' vector (world) for a given lean."""
        b = self.body
        up = (math.sin(lean) * d, -math.cos(lean))
        neck = (hip[0] + up[0] * b.torso * s, hip[1] + up[1] * b.torso * s)
        return neck, up

    def shoulders(self, hip, lean, d, s):
        b = self.body
        neck, up = self.torso_frame(hip, lean, d, s)
        # shoulder joints sit a little below the neck; far one is offset along the body normal
        nx, ny = -up[1] * d, up[0] * d   # body normal in world space (mirrors with d)
        base = (neck[0] - up[0] * 8 * s, neck[1] - up[1] * 8 * s)
        sF = (base[0] + nx * b.shoulder_gap * s * 0.5, base[1] + ny * b.shoulder_gap * s * 0.5)
        sB = (base[0] - nx * b.shoulder_gap * s * 0.5, base[1] - ny * b.shoulder_gap * s * 0.5)
        return neck, up, sF, sB

    # ---- named targets -------------------------------------------------
    def named_target(self, name, pose: Pose, side="F"):
        """World-space position for a named hand target, computed from the CURRENT body pose."""
        b, d, s = self.body, pose.dir, pose.scale
        if name in ("side", "side_"):
            name = "side_" + side
        anchor, dx, dy = NAMED_TARGETS[name]
        neck, up, sF, sB = self.shoulders(pose.hip, pose.lean, d, s)
        sh = sF if side == "F" else sB
        if anchor == "shoulder":
            L = b.arm * s
            return (sh[0] + d * dx * L, sh[1] + dy * L)
        if anchor == "hip":
            L = b.arm * s
            return (pose.hip[0] + d * dx * L, pose.hip[1] + dy * L)
        head = self.head_center(pose)
        r = b.head_r * s
        return (head[0] + d * dx * r * 1.0, head[1] + dy * r)

    def head_center(self, pose: Pose):
        b, d, s = self.body, pose.dir, pose.scale
        neck, up, _, _ = self.shoulders(pose.hip, pose.lean, d, s)
        ang = pose.head_tilt
        ux = up[0] * math.cos(ang) - up[1] * math.sin(ang) * d
        uy = up[1] * math.cos(ang) + up[0] * math.sin(ang) * d
        h = b.head_r * s + 6 * s
        return (neck[0] + ux * h, neck[1] + uy * h)

    # ---- solve ---------------------------------------------------------
    def solve(self, pose: Pose) -> Skeleton:
        b, d, s = self.body, pose.dir, pose.scale
        neck, up, sF, sB = self.shoulders(pose.hip, pose.lean, d, s)
        # Work in local space (facing +x) so the same elbow rule holds when mirrored.
        def arm(sh, tgt):
            lsh = self.to_local((0, 0), d, 1.0, *sh)
            ltg = self.to_local((0, 0), d, 1.0, *tgt)
            j, e, r = two_bone(lsh, ltg, b.upper_arm * s, b.forearm * s, side=+1)
            return (d * j[0], j[1]), (d * e[0], e[1]), r
        eF, hF, rF = arm(sF, pose.hand_F)
        eB, hB, rB = arm(sB, pose.hand_B)

        def leg(tgt):
            lh = self.to_local((0, 0), d, 1.0, *pose.hip)
            lt = self.to_local((0, 0), d, 1.0, *tgt)
            j, e, r = two_bone(lh, lt, b.thigh * s, b.shin * s, side=-1)  # knee forward
            return (d * j[0], j[1]), (d * e[0], e[1]), r
        kA, aA, rA = leg(pose.foot_A)
        kB, aB, rB2 = leg(pose.foot_B)
        return Skeleton(pose.hip, sF, sB, neck, self.head_center(pose), eF, hF, eB, hB, kA, aA, kB, aB,
                        {"F": rF, "B": rB, "A": rA, "Bleg": rB2})


# --------------------------------------------------------------------------
# arc-blended gestures between targets
# --------------------------------------------------------------------------


def arc_blend(shoulder, a, b, k, min_radius=46.0):
    """Interpolate a hand target from ``a`` to ``b`` around the shoulder, in angle and radius (not in a straight line).

    A straight line from knee to face passes right next to the shoulder, where the elbow whips around. The arc sweeps
    in front of the body like a real arm. The angle uses raw atan2 differences (no wrapping), so the sweep always goes
    through the front when the arm moves between the hanging and raised sides. Radius never drops below
    ``min(min_radius, radius_a, radius_b)``.
    """
    ax, ay = a[0] - shoulder[0], a[1] - shoulder[1]
    bx, by = b[0] - shoulder[0], b[1] - shoulder[1]
    ta, tb = math.atan2(ay, ax), math.atan2(by, bx)
    ra, rb = math.hypot(ax, ay), math.hypot(bx, by)
    th = lerp(ta, tb, k)
    r = max(lerp(ra, rb, k), min(min_radius, ra, rb))
    return (shoulder[0] + r * math.cos(th), shoulder[1] + r * math.sin(th))


# --------------------------------------------------------------------------
# written walking: one foot moves at a time, the planted foot never slides
# --------------------------------------------------------------------------


def make_walk(t0, t1, x0, x1, n, first="A", step_dur=0.38, lift=28.0):
    """Return ``(hip_keys, steps)`` for ``n`` written steps from ``x0`` to ``x1`` between ``t0`` and ``t1``.

    ``steps`` is a list of dicts ``{"t0","t1","foot","lead"}``; the foot lands at hip_x(t1) + rest + lead.
    ``lead = unit`` makes the planted foot swing from about +1 step ahead to -1 step behind the hip, so keep
    ``abs(unit)`` under roughly 0.35 x leg length (the proven limit: planted foot within about +-0.38 leg of the hip).
    The last two steps get ``lead = 0`` and land relative to the final hip position, so both feet settle exactly into the rest stance.
    """
    n = max(2, n + (n % 2))  # even count so both feet end in the rest stance
    slot = (t1 - t0) / n
    dur = min(step_dur, slot)
    unit = (x1 - x0) / n
    other = {"A": "B", "B": "A"}
    steps, foot = [], first
    for i in range(n):
        s0 = t0 + i * slot + (slot - dur) / 2
        lead = 0.0 if i >= n - 2 else unit
        steps.append({"t0": s0, "t1": s0 + dur, "foot": foot, "lead": lead, "lift": lift, "final": i >= n - 2})
        foot = other[foot]
    return steps


class Walker:
    """Hip path + foot paths for a list of walk segments (stateless in ``t``)."""

    def __init__(self, x0, rest_A, rest_B, segments, d=1):
        self.x0, self.rest = x0, {"A": rest_A, "B": rest_B}
        self.d = d
        self.segs = []
        for sg in segments:
            self.segs.append({**sg, "steps": make_walk(sg["t0"], sg["t1"], sg["x0"], sg["x1"], sg.get("steps", 4),
                                                       sg.get("first", "A"), sg.get("step_dur", 0.38),
                                                       sg.get("lift", 28.0))})

    def hip_x(self, t):
        x = self.x0
        for sg in self.segs:
            if t >= sg["t1"]:
                x = sg["x1"]
            elif t > sg["t0"]:
                return lerp(sg["x0"], sg["x1"], (t - sg["t0"]) / (sg["t1"] - sg["t0"]))
            else:
                break
        return x

    def foot(self, name, t):
        """(x, lift) of a foot: planted between steps, ``sin(pi u)`` arc during its own step."""
        x = self.hip_x(0) + self.d * self.rest[name]
        for sg in self.segs:
            for st in sg["steps"]:
                hip_ref = sg["x1"] if st["final"] else self.hip_x(st["t1"])  # the last two steps settle at the END position
                land = hip_ref + self.d * (self.rest[name] + st["lead"])
                if st["foot"] != name:
                    continue
                if t >= st["t1"]:
                    x = land
                elif t > st["t0"]:
                    u = (t - st["t0"]) / (st["t1"] - st["t0"])
                    return lerp(x, land, smooth(u)), math.sin(math.pi * u) * st["lift"]
                else:
                    return x, 0.0
        return x, 0.0


# --------------------------------------------------------------------------
# drawing
# --------------------------------------------------------------------------


def _cap(draw, p0, p1, w, fill):
    draw.line([p0, p1], fill=fill, width=int(round(w)))
    r = w / 2
    for p in (p0, p1):
        draw.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def draw_figure(draw, rig: Rig, pose: Pose, sk: Skeleton, ink, accent=None, ss=1.0, prop=None):
    """Draw order: far arm, far leg, torso, near leg, head, near arm. Coordinates are multiplied by ``ss``."""
    b, d, s = rig.body, pose.dir, pose.scale
    w = b.line * s * ss
    P = lambda p: (p[0] * ss, p[1] * ss)

    def foot_pts(ankle):
        # the toe points forward; the ankle target is `ankle_h` above the floor
        return P(ankle), P((ankle[0] + d * b.foot * s, ankle[1] + b.ankle_h * s * 0.2))

    dim = tuple(int(c * 0.72) for c in ink)
    # far arm and far leg: slightly darker so they read as behind
    _cap(draw, P(sk.shoulder_B), P(sk.elbow_B), w, dim)
    _cap(draw, P(sk.elbow_B), P(sk.hand_B), w, dim)
    _cap(draw, P(sk.hip), P(sk.knee_B), w, dim)
    _cap(draw, P(sk.knee_B), P(sk.ankle_B), w, dim)
    _cap(draw, *foot_pts(sk.ankle_B), w, dim)
    # torso
    _cap(draw, P(sk.hip), P(sk.neck), w * 1.15, ink)
    if accent:
        c = P(((sk.hip[0] + sk.neck[0]) / 2, (sk.hip[1] + sk.neck[1]) / 2))
        r = 7 * s * ss
        draw.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=accent)
    # near leg
    _cap(draw, P(sk.hip), P(sk.knee_A), w, ink)
    _cap(draw, P(sk.knee_A), P(sk.ankle_A), w, ink)
    _cap(draw, *foot_pts(sk.ankle_A), w, ink)
    # head
    hr = b.head_r * s * ss
    hc = P(sk.head)
    draw.ellipse((hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr), fill=ink)
    # eyes: two dots toward the facing side, pupils follow `look`
    bg = (20, 20, 24)
    for ex in (0.30, 0.78):
        cx = hc[0] + d * hr * ex
        cy = hc[1] - hr * 0.12
        er = hr * 0.19
        ry = er * (1 - 0.9 * pose.blink)
        draw.ellipse((cx - er, cy - ry, cx + er, cy + ry), fill=(255, 255, 255))
        pr = er * 0.55
        px = cx + d * pose.look[0] * er * 0.45
        py = cy + pose.look[1] * er * 0.45
        if pose.blink < 0.7:
            draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=bg)
    if prop:
        prop(draw, sk, ss)
    # near arm last: it crosses the torso, never the head by default
    _cap(draw, P(sk.shoulder_F), P(sk.elbow_F), w, ink)
    _cap(draw, P(sk.elbow_F), P(sk.hand_F), w, ink)
    hr2 = w * 0.62
    draw.ellipse((sk.hand_F[0] * ss - hr2, sk.hand_F[1] * ss - hr2, sk.hand_F[0] * ss + hr2, sk.hand_F[1] * ss + hr2), fill=ink)
