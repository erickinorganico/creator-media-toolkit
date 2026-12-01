# Two-bone IK with a fixed elbow side (JavaScript)

World space is y-down. `arm = [58, 56]` at scale 1; `s` is the character scale; local space faces +x (`dir = -1` mirrors the result).

```js
// Returns elbow and wrist. The elbow is always on n = (-uy, ux), the same side of the shoulder->hand line.
function ik2b(sh, tg, l1, l2, side = 1) {
  const dx = tg[0] - sh[0], dy = tg[1] - sh[1];
  const dist = Math.hypot(dx, dy), full = l1 + l2;
  const d = Math.min(Math.max(dist, 0.18 * full), 0.985 * full);   // wrist at most 98.5 % of the limb
  const ux = dist ? dx / dist : 0, uy = dist ? dy / dist : 1;
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const nx = -uy * side, ny = ux * side;                           // side = +1 arm, -1 leg (knee forward)
  return { elbow: [sh[0] + ux * a + nx * h, sh[1] + uy * a + ny * h],
           wrist: [sh[0] + ux * d, sh[1] + uy * d], ratio: dist / full };   // ratio > 1 => "arm out of reach"
}

// Arc blend around the shoulder: angle and radius, not a straight line. atan2 is NOT wrapped.
function arcBlend(sh, a, b, k, minR = 46) {
  const ax = a[0] - sh[0], ay = a[1] - sh[1], bx = b[0] - sh[0], by = b[1] - sh[1];
  const th = Math.atan2(ay, ax) + (Math.atan2(by, bx) - Math.atan2(ay, ax)) * k;
  const ra = Math.hypot(ax, ay), rb = Math.hypot(bx, by);
  const r = Math.max(ra + (rb - ra) * k, Math.min(minR, ra, rb));
  return [sh[0] + r * Math.cos(th), sh[1] + r * Math.sin(th)];
}
```

Nested blends: `hands: {F: [['thigh', 'mustache', k1], 'thigh', k2]}` evaluates the inner blend first, then blends with the outer target. Compute named targets from the **current** pose each frame, and blend the pose with the same `k`.

## Per-frame QA hooks (cost nothing when the hook is absent)

Push `{q, s, F: [shoulder, elbow, wrist], B: [...], aF, aB}` per character per frame, where `aF = |shoulder to target| / arm length`. A scanner then reports: `arm-out-of-reach` if `aF > 1.0`; `hand-jump` if the wrist moves more than 70 px between frames (scale 1); `elbow-jump` if the elbow moves more than 55 px. Turn off any film grain while measuring, otherwise grain hides small jumps.
