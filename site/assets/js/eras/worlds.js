// The world of each era: its background and its bed.
/* ---------- backgrounds: each era is a different world ---------- */
const BG = {
  pioneer(c, W, H, q) {
    // an old film reel
    c.fillStyle = '#dcdad3';
    c.fillRect(0, 0, W, H);
    c.save();
    c.globalAlpha = 0.07;
    c.fillStyle = INK;
    for (let i = 0; i < 7; i++) c.fillRect((((i * 397 + Math.floor(q * 30) * 131) % 1000) / 1000) * W, 0, 1.5, H);
    c.restore();
    const bar = Math.max(34, H * 0.062),
      g = bar * 1.25;
    c.fillStyle = '#15151c';
    c.fillRect(0, 0, W, bar);
    c.fillRect(0, H - bar, W, bar);
    c.fillStyle = '#dcdad3';
    for (let x = -((q * 900) % g) - g; x < W + g; x += g)
      for (const y of [bar * 0.28, H - bar * 0.72]) {
        c.beginPath();
        c.roundRect(x, y, bar * 0.62, bar * 0.44, 4);
        c.fill();
      }
  },
  dawn(c, W, H, q, n, L) {
    // the sun rises as the era goes on
    const t = q / n,
      g = c.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, `rgb(${mix(158, 130, t)},${mix(140, 200, t)},${mix(240, 255, t)})`);
    g.addColorStop(0.62, `rgb(255,${mix(150, 212, t)},${mix(130, 165, t)})`);
    g.addColorStop(1, '#ffd9a0');
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    const r = Math.min(W * 0.42, H * 0.4),
      y = mix(L.bedY + r * 0.5, L.bedY - r * 1.05, ease(t * 1.15));
    c.save();
    c.translate(L.cx, y);
    c.fillStyle = 'rgba(255,240,200,.17)';
    for (let i = 0; i < 18; i++) {
      c.rotate(Math.PI / 9);
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(-W * 0.13, -W * 1.6);
      c.lineTo(W * 0.06, -W * 1.6);
      c.fill();
    }
    c.restore();
    c.fillStyle = '#fff2c4';
    c.beginPath();
    c.arc(L.cx, y, r, 0, 7);
    c.fill();
    c.fillStyle = '#ffb08a';
    c.fillRect(0, L.bedY + L.w * 0.1, W, H);
  },
  hangtime(c, W, H, q, n, L) {
    // a stopwatch
    c.fillStyle = '#bfe3ff';
    c.fillRect(0, 0, W, H);
    const r = L.r,
      x = L.cx,
      y = L.cy,
      t = L.time;
    c.fillStyle = INK;
    c.beginPath();
    c.arc(x, y, r * 1.1, 0, 7);
    c.fill();
    c.save();
    c.translate(x, y);
    c.fillRect(-r * 0.08, -r * 1.27, r * 0.16, r * 0.22);
    c.beginPath();
    c.roundRect(-r * 0.17, -r * 1.38, r * 0.34, r * 0.14, 6);
    c.fill();
    c.rotate(0.72);
    c.fillRect(-r * 0.05, -r * 1.24, r * 0.1, r * 0.2);
    c.restore();
    c.fillStyle = PAPER;
    c.beginPath();
    c.arc(x, y, r, 0, 7);
    c.fill();
    c.fillStyle = 'rgba(230,0,70,.13)';
    c.beginPath();
    c.moveTo(x, y);
    c.arc(x, y, r * 0.97, -Math.PI / 2, -Math.PI / 2 + (t / 20) * Math.PI * 2);
    c.fill();
    c.fillStyle = INK;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = `900 ${r * 0.15}px BC`;
    for (let i = 0; i < 100; i++) {
      const a = (i / 100) * Math.PI * 2 - Math.PI / 2,
        big = i % 5 === 0;
      c.strokeStyle = INK;
      c.lineWidth = big ? r * 0.014 : r * 0.005;
      c.beginPath();
      c.moveTo(x + Math.cos(a) * r * 0.95, y + Math.sin(a) * r * 0.95);
      c.lineTo(x + Math.cos(a) * r * (big ? 0.88 : 0.91), y + Math.sin(a) * r * (big ? 0.88 : 0.91));
      c.stroke();
      if (i % 10 === 0) c.fillText(i ? i / 5 : 20, x + Math.cos(a) * r * 0.77, y + Math.sin(a) * r * 0.77);
    }
    const a = (t / 20) * Math.PI * 2 - Math.PI / 2;
    c.strokeStyle = RED;
    c.lineCap = 'round';
    c.lineWidth = r * 0.022;
    c.beginPath();
    c.moveTo(x - Math.cos(a) * r * 0.16, y - Math.sin(a) * r * 0.16);
    c.lineTo(x + Math.cos(a) * r * 0.93, y + Math.sin(a) * r * 0.93);
    c.stroke();
    c.lineCap = 'butt';
    c.fillStyle = RED;
    c.beginPath();
    c.arc(x, y, r * 0.045, 0, 7);
    c.fill();
  },
  bullseye(c, W, H, q, n, L) {
    // everything points at the cross
    c.fillStyle = '#1b3fe0';
    c.fillRect(0, 0, W, H);
    const R = Math.hypot(W, H) * 0.9;
    for (let i = 7; i > 0; i--) {
      c.fillStyle = i % 2 ? '#1b3fe0' : '#2a55ff';
      c.beginPath();
      c.ellipse(L.cx, L.bedY - L.w * 0.16, (R * i) / 7, ((R * i) / 7) * 0.78, 0, 0, 7);
      c.fill();
    }
  },
  allout(c, W, H, q, n, L) {
    // full power: one flat red field, two flights
    c.fillStyle = RED;
    c.fillRect(0, 0, W, H);
  },
  quad(c, W, H, q, n, L) {
    // a spiral with one turn for every somersault
    c.fillStyle = '#0b1047';
    c.fillRect(0, 0, W, H);
    const f = q % 1,
      turns = 4 * ease(Math.min(1, f * 1.5)),
      r = L.r;
    c.lineCap = 'round';
    for (let k = 0; k < 4; k++) {
      const rr = r * (0.55 + k * 0.2),
        end = Math.min(1, Math.max(0, turns - k));
      c.lineWidth = r * 0.035;
      c.strokeStyle = 'rgba(120,140,255,.16)';
      c.beginPath();
      c.arc(L.cx, L.cy, rr, 0, 7);
      c.stroke();
      if (end > 0) {
        c.strokeStyle = ['#ffffff', '#8fa2ff', '#ff6d9d', RED][k];
        c.beginPath();
        c.arc(L.cx, L.cy, rr, -Math.PI / 2, -Math.PI / 2 + end * Math.PI * 2);
        c.stroke();
      }
    }
    c.lineCap = 'butt';
  },
};
const BED = {
  pioneer: {
    web: 1,
    frame: '#15151c',
    pad: '#b9b6ac',
    under: '#8c8980',
    mesh: '#f4f2ea',
    mesh2: '#8c8980',
    spring: '#15151c',
    mark: '',
  },
  dawn: { frame: INK, pad: '#2348c8', under: '#3a2a55', mesh: '#fff', spring: '#dfe5ff', mark: RED, fine: 44 },
  hangtime: { frame: INK, pad: '#1d36c9', under: '#7fb2dd', mesh: '#fff', spring: '#f5f8ff', mark: RED },
  bullseye: { frame: INK, pad: '#0a1a86', under: '#7f97f2', mesh: '#fff', spring: '#dfe5ff', mark: RED, depth: 0.36 },
  allout: { frame: INK, pad: INK, under: '#a30034', mesh: '#fff', spring: '#ffd0dc', mark: INK },
  quad: { frame: '#3b48b8', pad: '#2137c4', under: '#141b6e', mesh: '#aebcff', spring: '#dfe5ff', mark: RED },
};
// where the feet landed around the cross: [u, v]
const PRINTS = [
  [-0.3, 0.3],
  [0.22, 0.7],
  [-0.16, 0.62],
  [0.13, 0.38],
  [-0.09, 0.45],
  [0.07, 0.58],
  [-0.05, 0.52],
  [0.03, 0.47],
  [0, 0.5],
  [0.01, 0.51],
];
