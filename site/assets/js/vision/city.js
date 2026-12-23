// A trampoline alone in an open field, and then the same trampoline in the middle of a great city at night.
import { ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { NIGHT, TAB_BAR, colourAt, narrow } from './tools.js';

const TOWERS = [ // place, width and height, from 0 to 1
  [0.02, 0.13, 0.62], [0.16, 0.1, 0.86], [0.27, 0.12, 0.52], [0.4, 0.09, 0.7], [0.5, 0.11, 0.46], [0.62, 0.1, 0.78], [0.73, 0.12, 0.58],
  [0.86, 0.12, 0.94],
];
const LAMPS = ['#ffd98f', '#ffd98f', '#ffb38a', '#2a357a'];

function tower(ctx, x, y, w, h, lit, seed) {
  ctx.fillStyle = '#1c2768';
  ctx.fillRect(x, y, w, h);
  const step = w / 4;
  for (let row = 1; row * step < h - step; row += 1) {
    for (let k = 0; k < 3; k += 1) {
      const number = (seed * 31 + row * 7 + k * 13) % 10;
      if (number / 10 > lit) continue;
      ctx.fillStyle = LAMPS[number % LAMPS.length];
      ctx.fillRect(x + step * (k + 0.68), y + row * step, step * 0.6, step * 0.55);
    }
  }
}

function crowd(ctx, x, y, w, rows, arrived, time) {
  const step = w / 22;
  for (let k = 0; k < rows * 22; k += 1) {
    const row = Math.floor(k / 22);
    const lift = still ? 0 : Math.max(0, Math.sin(time * 5 + k * 1.7)) * step * 0.3;
    if (((k * 17) % 22) / 22 >= arrived) continue;
    ctx.fillStyle = ['#ff9db3', '#ffd27a', '#9cc4ff', '#8fd6bd'][(k * 7) % 4];
    ctx.beginPath();
    ctx.arc(x + ((k % 22) + 0.5) * step, y + row * step * 0.9 - lift, step * 0.36, 0, 7);
    ctx.fill();
  }
}

export function cityScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const night = ease(part(q, 0.75, 1.05));
  const rise = ease(part(q, 0.85, 1.35));
  ctx.fillStyle = colourAt(['#bfe3ff', NIGHT], night);
  ctx.fillRect(0, 0, W, H);
  const [left, w] = phone ? [0, W] : [W * 0.48, W * 0.52];
  const top = phone ? Math.max(H * 0.42, 300) : 100;
  const floor = phone ? H - TAB_BAR - 46 : H * 0.84;
  TOWERS.forEach(([place, wide, tall], k) => {
    const height = (floor - top) * tall * ease(part(rise, k * 0.06, 0.5 + k * 0.06));
    if (height > 1) tower(ctx, left + place * w, floor - height, wide * w, height, part(q, 1.05, 1.6), k + 1);
  });
  ctx.fillStyle = colourAt(['#8fd6bd', '#0f1c6c'], night);
  ctx.fillRect(0, floor, W, H - floor);
  const x = left + w / 2;
  const far = Math.min(w * 0.12, (floor - top) * 0.22);
  const near = Math.min(w * 0.27, (floor - top) * 0.42);
  const size = mix(far, near, rise);
  if (rise > 0) crowd(ctx, left + w * 0.04, floor - size * 0.16, w * 0.92, 3, part(q, 1.15, 1.6), time);
  jumper(ctx, x, floor + size * 0.1, size, still ? 0.7 : time, 1.8);
}
