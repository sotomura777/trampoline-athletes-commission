// Drawing: the athlete (a jointed figure printed in ink, paper and halftone) and the trampoline bed.
const INK = '#0a0f3c',
  PAPER = '#fffaf4',
  RAD = Math.PI / 180;
const POSES = {
  straight: { hip: 0, knee: 0, arm: 4, elbow: 0 },
  tuck: { hip: 134, knee: 138, arm: 62, elbow: 28, grab: 1, at: 0.5 },
  pike: { hip: 138, knee: 0, arm: 78, elbow: 6, grab: 1, at: 0.45 },
  up: { hip: 0, knee: 0, arm: 168, elbow: 0 },
  crouch: { hip: 42, knee: 62, arm: 120, elbow: 0 },
};
const mix = (a, b, t) => a + (b - a) * t;
const ease = t => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const blend = (p, q, t) => ({
  hip: mix(p.hip, q.hip, t),
  knee: mix(p.knee, q.knee, t),
  arm: mix(p.arm, q.arm, t),
  elbow: mix(p.elbow, q.elbow, t),
  grab: mix(p.grab || 0, q.grab || 0, t),
  at: p.at || q.at || 0.5,
});
const step = (p, deg, len) => [p[0] + Math.sin(deg * RAD) * len, p[1] - Math.cos(deg * RAD) * len];

let dotTile = null;
function halftone(ctx) {
  if (!dotTile) {
    dotTile = document.createElement('canvas');
    dotTile.width = dotTile.height = 7;
    const c = dotTile.getContext('2d');
    c.fillStyle = INK;
    for (const [x, y] of [
      [1.75, 1.75],
      [5.25, 5.25],
    ]) {
      c.beginPath();
      c.arc(x, y, 1.45, 0, 7);
      c.fill();
    }
  }
  return ctx.createPattern(dotTile, 'repeat');
}
// a limb: a chain of circles joined by their outer tangents. pts = [[x, y, radius], ...]
function limb(ctx, pts, fill) {
  ctx.fillStyle = fill;
  pts.forEach((p, i) => {
    ctx.beginPath();
    ctx.arc(p[0], p[1], Math.max(p[2], 0.001), 0, 7);
    ctx.fill();
    const q = pts[i + 1];
    if (!q) return;
    const a = Math.atan2(q[1] - p[1], q[0] - p[0]),
      d = Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (d <= Math.abs(p[2] - q[2])) return;
    const b = Math.acos((p[2] - q[2]) / d);
    ctx.beginPath();
    ctx.moveTo(p[0] + Math.cos(a + b) * p[2], p[1] + Math.sin(a + b) * p[2]);
    ctx.lineTo(q[0] + Math.cos(a + b) * q[2], q[1] + Math.sin(a + b) * q[2]);
    ctx.lineTo(q[0] + Math.cos(a - b) * q[2], q[1] + Math.sin(a - b) * q[2]);
    ctx.lineTo(p[0] + Math.cos(a - b) * p[2], p[1] + Math.sin(a - b) * p[2]);
    ctx.fill();
  });
}
const lerpPt = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)];

// arm of two lengths from the shoulder to a target; the elbow bends towards the back
function reach(from, to, a, b) {
  let dx = to[0] - from[0],
    dy = to[1] - from[1],
    d = Math.hypot(dx, dy) || 1;
  const m = Math.max(Math.abs(a - b) + 0.01, Math.min(d, (a + b) * 0.999)),
    k = Math.atan2(dy, dx);
  const w = k + Math.acos(Math.max(-1, Math.min(1, (a * a + m * m - b * b) / (2 * a * m))));
  return [
    [from[0] + Math.cos(w) * a, from[1] + Math.sin(w) * a],
    [from[0] + Math.cos(k) * m, from[1] + Math.sin(k) * m],
  ];
}
// x, y = middle of the body; size = height of the athlete; turn = rotation in degrees; flat = one colour (for the trail)
function athlete(ctx, x, y, size, turn, pose, look, flat) {
  const S = v => v * size,
    W = look.woman ? 0.9 : 1;
  const hip0 = [0, 0],
    sh0 = step(hip0, turn, S(0.285));
  const fold = Math.min(1, pose.hip / 130),
    mid = lerpPt(hip0, sh0, 0.35),
    kneeMid = step(hip0, turn + 180 - pose.hip, S(0.12));
  const centre = lerpPt(mid, kneeMid, 0.35 * fold),
    o = p => [p[0] - centre[0] + x, p[1] - centre[1] + y];
  const hip = o(hip0),
    sh = o(sh0),
    thigh = turn + 180 - pose.hip,
    shin = thigh + pose.knee;
  const curl = fold * 24,
    headDir = turn + curl;
  const knee = step(hip, thigh, S(0.25)),
    ankle = step(knee, shin, S(0.235)),
    toe = step(ankle, shin - 8, S(0.085));
  const upper = turn + 180 - pose.arm,
    free = step(step(sh, upper, S(0.165)), upper - pose.elbow, S(0.15));
  const [elbow, wrist] = reach(sh, lerpPt(free, lerpPt(knee, ankle, pose.at || 0.5), pose.grab || 0), S(0.165), S(0.15)),
    fore = Math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]),
    hand = [wrist[0] + Math.cos(fore) * S(0.045), wrist[1] + Math.sin(fore) * S(0.045)];
  const neck = step(sh, headDir, S(0.055)),
    head = step(sh, headDir, S(0.125));
  const leg = d => {
    const s = (a, r) => [a[0] + d, a[1] + d * 0.3, S(r) * W];
    const c = lerpPt(knee, ankle, 0.3);
    return [s(hip, 0.068), s(lerpPt(hip, knee, 0.45), 0.058), s(knee, 0.041), s(c, 0.043), s(ankle, 0.023), s(toe, 0.015)];
  };
  const arm = d => {
    const s = (a, r) => [a[0] + d, a[1] + d * 0.3, S(r) * W];
    return [
      s(sh, 0.04),
      s(lerpPt(sh, elbow, 0.4), 0.036),
      s(elbow, 0.025),
      s(lerpPt(elbow, wrist, 0.35), 0.025),
      s(wrist, 0.016),
      s(hand, 0.017),
    ];
  };
  const chest = lerpPt(hip, sh, 0.78),
    waist = lerpPt(hip, sh, 0.4),
    out = v => step([0, 0], turn + 90, S(v));
  const ch = [chest[0] + out(0.008)[0], chest[1] + out(0.008)[1], S(look.woman ? 0.066 : 0.078)];
  const trunk = [[hip[0], hip[1], S(0.07) * W], [waist[0], waist[1], S(0.058) * W], ch, [sh[0], sh[1], S(0.05) * W]];
  const skull = [
    [head[0], head[1], S(0.057)],
    [...step(head, headDir + 125, S(0.03)), S(0.034)],
  ];
  if (flat) {
    [
      leg(0),
      arm(0),
      trunk,
      [
        [...sh, S(0.03)],
        [...neck, S(0.028)],
      ],
      skull,
      [[...head, S(0.066)]],
    ].forEach(l => limb(ctx, l, flat));
    if (look.hair === 'bun') limb(ctx, [[...step(head, headDir - 38, S(0.07)), S(0.026)]], flat);
    return { head, hand };
  }

  const dots = halftone(ctx),
    grow = (l, r) => l.map(p => [p[0], p[1], p[2] + r]);
  const light = (l, k, f) =>
    limb(
      ctx,
      l.map(p => [p[0] - p[2] * 0.22, p[1] - p[2] * 0.22, p[2] * k]),
      f,
    );
  const e = Math.max(1.6, size * 0.0065),
    off = size * 0.02;
  const part = (l, base, shade) => {
    limb(ctx, grow(l, e), INK);
    limb(ctx, l, base);
    if (shade) {
      limb(ctx, l, dots);
      light(l, 0.74, base);
    }
  };
  // far arm and leg, in shade
  const farLeg = leg(off),
    farArm = arm(off * 1.4);
  [farArm, farLeg].forEach(l => {
    limb(ctx, grow(l, e), INK);
    limb(ctx, l, PAPER);
    limb(ctx, l, dots);
  });
  part(
    [
      [...sh, S(0.03)],
      [...neck, S(0.027)],
    ],
    PAPER,
    true,
  );
  // hair behind, head, face
  const back = headDir - 90,
    crown = step(head, headDir - 25, S(0.016));
  if (look.hair === 'bun') limb(ctx, [[...step(head, headDir - 38, S(0.07)), S(0.026)]], INK);
  if (look.hair === 'tail') {
    const r = step(head, back + 25, S(0.055));
    limb(
      ctx,
      [
        [...r, S(0.018)],
        [...step(r, back - 25, S(0.06)), S(0.02)],
        [...step(r, back - 45, S(0.12)), S(0.006)],
      ],
      INK,
    );
  }
  part(skull, PAPER, false);
  const nose = r => [
    [...step(head, headDir + 84, S(0.05)), S(0.012) + r],
    [...step(head, headDir + 97, S(0.061)), S(0.0065) + r],
  ];
  limb(ctx, nose(e * 0.8), INK);
  limb(ctx, nose(0), PAPER);
  limb(ctx, skull, PAPER);
  ctx.save();
  ctx.beginPath();
  ctx.arc(head[0], head[1], S(0.0635), 0, 7);
  ctx.clip();
  limb(
    ctx,
    [
      [...step(head, back - 12, S(0.05)), S(0.03)],
      [...step(head, back + 38, S(0.05)), S(0.04)],
      [...step(head, headDir + 8, S(0.055)), S(0.034)],
      [...step(head, headDir + 48, S(0.066)), S(0.018)],
    ],
    INK,
  );
  ctx.restore();
  limb(ctx, [[...step(head, headDir + 86, S(0.034)), S(0.0055)]], INK);
  limb(ctx, [[...step(head, back - 4, S(0.012)), S(0.011)]], PAPER);
  // near leg: long white trousers for men, bare leg for women; then the leotard
  const near = leg(0);
  part(near, PAPER, true);
  const shirt = look.top || RED;
  limb(ctx, grow(trunk, e), INK);
  limb(ctx, trunk, shirt);
  limb(ctx, trunk, dots);
  light(trunk, 0.72, shirt);
  // chest stripe, cut to the shape of the leotard
  const a = step(chest, turn + 90, S(0.09)),
    b = step(waist, turn - 90, S(0.07));
  ctx.save();
  ctx.beginPath();
  trunk.forEach(p => {
    ctx.moveTo(p[0] + p[2], p[1]);
    ctx.arc(p[0], p[1], p[2], 0, 7);
  });
  ctx.clip();
  ctx.strokeStyle = shirt === '#fff' ? RED : '#fff';
  ctx.lineWidth = S(0.017);
  ctx.beginPath();
  ctx.moveTo(...a);
  ctx.lineTo(...b);
  ctx.stroke();
  ctx.restore();
  if (!look.woman) {
    const w = lerpPt(hip, sh, 0.1);
    limb(
      ctx,
      [
        [...step(w, turn + 90, S(0.055)), S(0.008)],
        [...step(w, turn - 90, S(0.055)), S(0.008)],
      ],
      INK,
    );
  }
  part(arm(0), PAPER, true);
  return { head, hand };
}
