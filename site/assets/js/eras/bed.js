// Drawing: the trampoline bed.
// the bed in perspective. dip 0..1 = how far it is pushed down in the middle
function bed(ctx, cx, y, w, o) {
  const depth = w * (o.depth || 0.2),
    half = w / 2;
  const P = (u, v) => {
    const s = 1 - 0.3 * v,
      d = Math.max(0, 1 - Math.hypot(u / 0.75, (v - 0.5) / 0.5));
    return [cx + u * half * s, y - v * depth + (o.dip || 0) * w * 0.1 * d * d];
  };
  const line = (u0, v0, u1, v1, col, lw) => {
    ctx.strokeStyle = col;
    ctx.lineWidth = lw;
    ctx.beginPath();
    for (let i = 0; i <= 24; i++) {
      const p = P(mix(u0, u1, i / 24), mix(v0, v1, i / 24));
      i ? ctx.lineTo(...p) : ctx.moveTo(...p);
    }
    ctx.stroke();
  };
  const poly = (pts, f) => {
    ctx.fillStyle = f;
    ctx.beginPath();
    pts.forEach((p, i) => (i ? ctx.lineTo(...P(...p)) : ctx.moveTo(...P(...p))));
    ctx.closePath();
    ctx.fill();
  };
  const lw = Math.max(1, w / 700);
  // legs of the frame
  ctx.strokeStyle = o.frame;
  ctx.lineWidth = w * 0.009;
  [
    [-1.02, 0],
    [1.02, 0],
    [-0.35, 0],
    [0.35, 0],
  ].forEach(([u, v]) => {
    const p = P(u, v);
    ctx.beginPath();
    ctx.moveTo(p[0], p[1]);
    ctx.lineTo(p[0] + u * w * 0.02, p[1] + w * (o.leg || 0.5));
    ctx.stroke();
  });
  poly(
    [
      [-1.12, -0.16],
      [1.12, -0.16],
      [1.12, 1.16],
      [-1.12, 1.16],
    ],
    o.pad,
  );
  poly(
    [
      [-0.98, 0.02],
      [0.98, 0.02],
      [0.98, 0.98],
      [-0.98, 0.98],
    ],
    o.under,
  );
  if (o.web) {
    // wide woven straps
    for (let i = 0; i <= 22; i++) line(-0.9 + (i * 1.8) / 22, 0.06, -0.9 + (i * 1.8) / 22, 0.94, o.mesh, w * 0.022);
    for (let i = 0; i <= 8; i++) line(-0.92, 0.08 + (i * 0.84) / 8, 0.92, 0.08 + (i * 0.84) / 8, i % 2 ? o.mesh2 : o.mesh, w * 0.008);
  } else {
    const n = o.fine || 64;
    ctx.globalAlpha = 0.85;
    for (let i = 0; i <= n; i++) line(-0.9 + (i * 1.8) / n, 0.08, -0.9 + (i * 1.8) / n, 0.92, o.mesh, lw);
    for (let i = 0; i <= n / 3; i++) line(-0.9, 0.08 + (i * 0.84) / (n / 3), 0.9, 0.08 + (i * 0.84) / (n / 3), o.mesh, lw);
    ctx.globalAlpha = 1;
  }
  for (let i = 0; i <= 40; i++) {
    const u = -0.96 + (i * 1.92) / 40;
    line(u, -0.02, u, 0.07, o.spring, lw * 2.2);
    line(u, 0.93, u, 1, o.spring, lw * 1.4);
  }
  if (o.mark) {
    const m = w * 0.0058,
      c = o.mark;
    line(-0.9, 0.08, 0.9, 0.08, c, m);
    line(-0.9, 0.92, 0.9, 0.92, c, m);
    line(-0.9, 0.08, -0.9, 0.92, c, m);
    line(0.9, 0.08, 0.9, 0.92, c, m);
    line(-0.45, 0.08, -0.45, 0.92, c, m);
    line(0.45, 0.08, 0.45, 0.92, c, m);
    line(-0.9, 0.25, 0.9, 0.25, c, m);
    line(-0.9, 0.75, 0.9, 0.75, c, m);
    line(-0.09, 0.5, 0.09, 0.5, c, m * 1.8);
    line(0, 0.36, 0, 0.64, c, m * 1.8);
  }
  return P;
}
