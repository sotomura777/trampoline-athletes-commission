// The trampoline parks, one square each: a few, then many, and in the end one of them opens to show our sport.
import { ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow } from './tools.js';

const COLOURS = ['#1f4fd8', '#ff9db3', '#ffb84d', '#58c2a0', '#7fa9ff'];
const TILES = ['#ffd98f', '#bfe3ff', '#ffc1cf', '#b9ecd9'];

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.5, y: 76, w: W * 0.5, h: H - 76 };
  const top = Math.max(H * 0.45, 330); // below the words
  return { x: 0, y: top, w: W, h: H - top - TAB_BAR };
}

function grid(count, { w, h }) {
  const columns = Math.ceil(Math.sqrt((count * w) / h));
  const rows = Math.ceil(count / columns);
  return { columns, rows, wide: w / columns, tall: h / rows };
}

function crowd(ctx, box, time) {
  for (let k = 0; k < 4; k += 1) {
    const [w, h] = [box.w / 2, box.h / 2];
    const [x, y] = [box.x + (k % 2) * w, box.y + Math.floor(k / 2) * h];
    ctx.fillStyle = TILES[k];
    ctx.fillRect(x, y, w + 1, h + 1);
    jumper(ctx, x + w / 2, y + h * 0.88, Math.min(w * 0.36, h * 0.38), still ? 0.7 : time + k * 0.43, 1.3 + k * 0.1);
  }
}

export function parksScene(first, latest) {
  // the parks appear all over the place, in an order that is always the same
  const chance = (k) => Math.abs(Math.sin(k * 127.1 + 3.7) * 43758.5) % 1;
  const order = Array.from({ length: latest }, (_, k) => k).sort((a, b) => chance(a) - chance(b));
  return (ctx, W, H, q, time) => {
    const box = area(W, H);
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const leave = ease(part(q, 0.8, 1.05));
    if (leave < 1) crowd(ctx, box, time);
    if (leave === 0) return;
    ctx.globalAlpha = leave;
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(box.x, box.y, box.w, box.h);
    const { columns, wide, tall } = grid(latest, box);
    const count = mix(first, latest, ease(part(q, 1.9, 2.7)));
    for (let k = 0; k < count; k += 1) {
      const place = order[k];
      ctx.fillStyle = COLOURS[place % COLOURS.length];
      const [x, y] = [box.x + (place % columns) * wide, box.y + Math.floor(place / columns) * tall];
      ctx.fillRect(x + wide * 0.12, y + tall * 0.12, wide * 0.76, tall * 0.76);
    }
    ctx.globalAlpha = 1;
    ourSport(ctx, box, ease(part(q, 2.95, 3.4)), time);
  };
}

function ourSport(ctx, box, open, time) {
  if (open <= 0) return;
  const side = Math.min(box.w, box.h) * 0.74 * open;
  const [x, y] = [box.x + box.w / 2, box.y + box.h / 2];
  ctx.fillStyle = '#fffaf4';
  ctx.fillRect(x - side * 0.54, y - side * 0.54, side * 1.08, side * 1.08);
  ctx.fillStyle = '#bfe3ff';
  ctx.fillRect(x - side / 2, y - side / 2, side, side);
  jumper(ctx, x, y + side * 0.4, side * 0.38, still ? 0.7 : time, 1.8);
}
