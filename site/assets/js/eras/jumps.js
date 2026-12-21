// One jump: the athletes, the photos and the trail.
/* ---------- one jump ---------- */
function flight(f) {
  return 4 * f * (1 - f);
}
function poseAt(trick, f) {
  const P = POSES[trick] || POSES.straight,
    inn = ease((f - 0.1) / 0.2),
    outt = ease((f - 0.74) / 0.18);
  return f < 0.3 ? blend(POSES.up, P, inn) : f < 0.74 ? P : blend(P, POSES.up, outt);
}
const TURNS = { tuck: 2, pike: 1, straight: 1, up: 0 },
  HOLD = { tuck: 325, pike: 300, straight: 180, up: 0 };
// rotation passes slowly through its best picture in the middle of the jump, where the reader stops
function turnAt(trick, f, turns) {
  const n = turns || TURNS[trick] || 0;
  if (!n) return 0;
  const hold = (n - 1) * 360 + HOLD[trick],
    a = f < 0.5 ? hold * Math.pow(ease(f / 0.5), 0.8) : mix(hold, n * 360, Math.pow((f - 0.5) / 0.5, 1.6));
  return a;
}
function label(c, L, w, x, y, dark) {
  if (!w.name) return;
  const s = L.small ? 15 : 21;
  c.font = `italic 900 ${s}px BC`;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  const t = w.name.toUpperCase(),
    tw = c.measureText(t).width;
  c.save();
  c.translate(x, y);
  c.transform(1, 0, -0.18, 1, 0, 0);
  c.fillStyle = dark ? PAPER : INK;
  c.fillRect(-tw / 2 - 10, -s * 0.78, tw + 20, s * 1.5);
  c.restore();
  c.fillStyle = dark ? INK : PAPER;
  c.fillText(t, x, y);
}
function drawPhoto(c, im, x, y, h, rot, alpha) {
  const w = (h * im.width) / im.height;
  c.save();
  c.globalAlpha = alpha;
  c.translate(x, y);
  c.rotate(rot * RAD);
  c.drawImage(im, -w / 2, -h / 2, w, h);
  c.restore();
}

function scene(s) {
  const { W, H, e, q } = s,
    c = s.cv.getContext('2d'),
    n = e.beats.length;
  if (!W) return;
  c.setTransform(s.d, 0, 0, s.d, 0, 0);
  const small = W < 820,
    i = Math.min(n - 1, Math.floor(q)),
    f = Math.min(0.999, q - i),
    b = e.beats[i],
    rule = b.kind === 'rule';
  const L = {
    small,
    cx: small ? W * 0.5 : W * 0.69,
    bedY: small ? H * 0.55 : H * 0.87,
    w: small ? W * 0.82 : Math.min(W * 0.5, H * 0.95),
  };
  L.fig = small ? H * 0.27 : Math.min(H * 0.44, W * 0.32);
  L.r = small ? Math.min(W * 0.4, H * 0.205) : Math.min(W * 0.25, H * 0.37);
  L.cy = small ? H * 0.29 : H * 0.45;
  const done = Math.min(1, q / (n - 1));
  L.time = 18.04 * Math.min(1, q / 2.5);
  BG[e.id](c, W, H, q, n, L);
  const night = e.id === 'quad' || e.id === 'bullseye',
    ghost = {
      pioneer: 'rgb(10,15,60)',
      dawn: 'rgb(120,30,80)',
      hangtime: 'rgb(35,72,255)',
      bullseye: 'rgb(255,255,255)',
      allout: 'rgb(255,255,255)',
      quad: 'rgb(255,255,255)',
    }[e.id];
  const ph = b.who[0].photo;
  if (ph === 'portrait' && photos.portrait.ok) {
    portrait(c, W, H, L, f);
    return;
  }
  const contact = rule ? 0 : Math.max(0, 1 - Math.min(f, 1 - f) / 0.09),
    P = bed(c, L.cx, L.bedY, L.w, { ...BED[e.id], dip: contact, leg: small ? 0.045 : 0.5 });
  if (e.id === 'bullseye') {
    // footprints collect around the cross
    const k = Math.min(PRINTS.length, Math.ceil((q / (n - 1)) * PRINTS.length));
    c.fillStyle = INK;
    for (let j = 0; j < k; j++)
      for (const d of [-0.022, 0.022]) {
        const p = P(PRINTS[j][0] + d, PRINTS[j][1]);
        c.globalAlpha = 0.35 + (0.65 * j) / PRINTS.length;
        c.beginPath();
        c.ellipse(p[0], p[1], L.w * 0.0075, L.w * 0.011, 0, 0, 7);
        c.fill();
      }
    c.globalAlpha = 1;
  }
  const centreY = P(0, 0.5)[1];
  if (ph === 'double' && photos.flight.ok) {
    doubles(c, L, f, centreY);
    return;
  }
  const pair = b.who.length > 1;
  if (rule) {
    // standing on the bed, arms up
    const t = ease(Math.min(1, f * 5)),
      h = L.fig * (small ? 1.02 : 1.12);
    b.who.forEach((w, k) => {
      const x = L.cx + (k ? 1 : -1) * L.w * 0.2,
        y = centreY - h * 0.47 - (1 - t) * H * 0.25 * (k ? 1.4 : 1),
        bob = REDUCED ? 0 : Math.sin(f * 9 + k) * h * 0.012;
      if (e.id === 'quad') outline(c, s, x, y + bob, h, 0, POSES.up, w);
      athlete(c, x, y + bob, h, 0, POSES.up, w);
      label(c, L, { name: last(w, 1) }, x, centreY + (small ? 14 : 24), night);
    });
    return;
  }
  const span = small ? 0.1 : 0.16,
    top = small ? H * 0.17 : H * 0.27,
    h = pair ? L.fig * 0.86 : L.fig;
  b.who.forEach((w, k) => {
    const side = pair ? (k ? 1 : -1) * L.w * 0.27 : 0,
      at = g => {
        const m = Math.max(0, Math.min(1, g));
        return [L.cx + side + (pair ? 0 : (m - 0.5) * 2 * L.w * span), mix(centreY - h * 0.47, top + h * 0.42, flight(m))];
      };
    const sp = e.id === 'quad' && w.trick === 'tuck' ? 4 : 0,
      g = pair ? f : f;
    if (!REDUCED)
      for (let j = 5; j > 0; j--) {
        const p = g - j * 0.052;
        if (p < 0.02) continue;
        const [x, y] = at(p);
        ghostAt(c, s, x, y, h, turnAt(w.trick, p, sp), poseAt(w.trick, p), w, ghost, 0.3 - j * 0.045);
      }
    const [x, y] = at(g),
      land = POSES.crouch,
      near = Math.min(g, 1 - g),
      ps = near < 0.05 ? blend(land, POSES.up, near / 0.05) : poseAt(w.trick, g);
    if (e.id === 'quad') outline(c, s, x, y, h, turnAt(w.trick, g, sp), ps, w);
    athlete(c, x, y, h, turnAt(w.trick, g, sp), ps, w);
    if (w.name && f > 0.16 && f < 0.9) label(c, L, w, L.cx + side, Math.min(centreY - 14, y + h * 0.5 + (small ? 14 : 26)), night);
  });
  if (e.id === 'hangtime') {
    c.font = `italic 900 ${L.r * 0.3}px BC`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    const t = L.time.toFixed(2),
      x = small ? L.r * 0.36 : L.cx - L.r * 1.18,
      y = small ? H * 0.07 : H * 0.1;
    c.fillStyle = RED;
    c.fillText(t, x, y);
    c.font = `600 ${small ? 12 : 15}px IT`;
    c.fillStyle = INK;
    c.fillText(small ? 'seconds' : 'seconds in the air', x, y + L.r * 0.2 + 4);
  }
  if (e.id === 'quad') {
    const k = Math.min(4, Math.max(1, Math.ceil(4 * ease(Math.min(1, f * 1.5)) - 0.02)));
    c.font = `italic 900 ${L.r * 0.5}px BC`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = '#fff';
    c.fillText('×' + k, small ? L.r * 0.32 : L.cx - L.r * 1.25, small ? H * 0.075 : H * 0.12);
  }
}
// a ghost of the athlete for the trail: drawn solid off screen, then laid down as one flat tint
let gc = null; // reused canvas
function ghostAt(c, s, x, y, h, turn, pose, look, col, alpha) {
  const n = Math.ceil(h * 1.5);
  if (!gc) gc = document.createElement('canvas');
  if (gc.width !== n) gc.width = gc.height = n;
  const g = gc.getContext('2d');
  g.clearRect(0, 0, n, n);
  athlete(g, n / 2, n / 2, h, turn, pose, look, col);
  c.globalAlpha = alpha;
  c.drawImage(gc, x - n / 2, y - n / 2);
  c.globalAlpha = 1;
}
// a white edge, like a sticker, so dark hair is visible on the dark era
function outline(c, s, x, y, h, turn, pose, look) {
  for (let k = 0; k < 8; k++)
    ghostAt(c, s, x + Math.cos((k * Math.PI) / 4) * h * 0.013, y + Math.sin((k * Math.PI) / 4) * h * 0.013, h, turn, pose, look, PAPER, 1);
}
// two free routines: Pedro's own flight photo repeated along two arcs, like a strobe camera
function doubles(c, L, f, base) {
  const im = photos.flight,
    t = ease(Math.min(1, f * 1.7)),
    N = 6;
  [0, 1].forEach(r => {
    const x0 = L.cx - L.w * (L.small ? 0.53 : 0.62) + r * L.w * (L.small ? 0.53 : 0.62),
      wide = L.w * (L.small ? 0.53 : 0.62),
      top = L.small ? L.bedY * 0.2 : L.bedY * 0.2,
      h = L.fig * (L.small ? 0.78 : 0.86),
      end = Math.max(0, Math.min(1, t * 2 - r));
    const pos = u => [x0 + u * wide, mix(base - h * 0.3, top + h * 0.42, flight(u))];
    c.strokeStyle = 'rgba(255,255,255,.55)';
    c.lineWidth = 2.5;
    c.setLineDash([2, 9]);
    c.lineCap = 'round';
    c.beginPath();
    for (let k = 0; k <= 40 * end; k++) {
      const p = pos(k / 40);
      k ? c.lineTo(...p) : c.moveTo(...p);
    }
    c.stroke();
    c.setLineDash([]);
    c.lineCap = 'butt';
    for (let k = 0; k <= N; k++) {
      const u = k / N;
      if (u > end || k === N / 2) continue;
      const p = pos(u);
      drawPhoto(c, im, p[0], p[1], h * 0.82, 180 + u * 360, 0.13 + 0.22 * (1 - Math.abs(u - 0.5) * 2));
    }
    if (end > 0.5) {
      const p = pos(0.5);
      drawPhoto(c, im, p[0], p[1], h, 0 + (r ? 8 : -8), 1);
    }
  });
}
function portrait(c, W, H, L, f) {
  const im = photos.portrait,
    t = ease(Math.min(1, f * 2.4)),
    h = L.small ? H * 0.56 : H * 0.97,
    w = (h * im.width) / im.height,
    x = L.cx - w / 2 + (1 - t) * W * 0.12,
    y = (L.small ? H * 0.575 : H) - h * (L.small ? 1 : 0.985);
  c.save();
  if (L.small) {
    c.beginPath();
    c.rect(0, 0, W, H * 0.575);
    c.clip();
  }
  const g = photos.flight;
  if (g.ok)
    for (let k = 0; k < 5; k++) {
      const u = (k + 0.5) / 5,
        fx = L.cx - W * (L.small ? 0.6 : 0.34) + u * W * (L.small ? 1.2 : 0.68);
      drawPhoto(c, g, fx, y + h * (0.62 - 0.42 * flight(u)) - f * 30, h * 0.5, 180 + u * 360, 0.2);
    }
  c.globalAlpha = 0.9;
  c.fillStyle = INK;
  c.translate(-(L.small ? 12 : 26) * t, L.small ? 8 : 14);
  shadow(c, im, x, y, w, h);
  c.translate((L.small ? 12 : 26) * t, -(L.small ? 8 : 14));
  c.globalAlpha = 1;
  c.drawImage(im, x, y, w, h);
  c.restore();
  label(c, L, { name: 'Pedro Ferreira' }, L.cx, L.small ? H * 0.55 : H * 0.8, true);
}
let shade = null;
function shadow(c, im, x, y, w, h) {
  if (!shade) {
    shade = document.createElement('canvas');
    shade.width = im.width;
    shade.height = im.height;
    const d = shade.getContext('2d');
    d.drawImage(im, 0, 0);
    d.globalCompositeOperation = 'source-in';
    d.fillStyle = INK;
    d.fillRect(0, 0, im.width, im.height);
  }
  c.drawImage(shade, x, y, w, h);
}
