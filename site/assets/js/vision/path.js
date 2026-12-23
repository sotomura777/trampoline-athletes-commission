// The way of a sport that grows: the park, the club and the great arena. The scroll walks from one to the next.
import { INK, ease, mix, part, still } from '../anim/pen.js';
import { sunAndRays } from './light.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow } from './tools.js';

const PLACES = [{ sky: '#ffc1cf', ground: '#ff9db3' }, { sky: '#bfe3ff', ground: '#8fc4f2' }, { sky: '#ffd98f', ground: '#1f4fd8' }];

function people(ctx, x, y, width, rows, colour, time) {
  const size = width / 13;
  ctx.fillStyle = colour;
  for (let row = 0; row < rows; row += 1) {
    for (let k = 0; k < 13; k += 1) {
      const lift = still ? 0 : Math.max(0, Math.sin(time * 5 + k * 1.7 + row)) * size * 0.25;
      const [px, py] = [x - width / 2 + (k + 0.5 + (row % 2) * 0.4) * size, y + row * size * 0.95 - lift];
      ctx.beginPath();
      ctx.arc(px, py, size * 0.3, 0, 7);
      ctx.fill();
      ctx.fillRect(px - size * 0.36, py + size * 0.32, size * 0.72, size * 1.4);
    }
  }
}

function park(ctx, x, floor, unit, time) {
  [-0.62, 0, 0.62].forEach((side, k) => {
    jumper(ctx, x + side * unit, floor - (k % 2) * unit * 0.14, unit * 0.28, time + k * 0.5, 1.2 + k * 0.15);
  });
}

const COACH = [ // body, legs and arms, from the floor up
  [[0, 0.8], [0, 0.42]], [[0, 0.42], [-0.12, 0]], [[0, 0.42], [0.12, 0]], [[0, 0.74], [-0.26, 0.95]], [[0, 0.74], [0.16, 0.5]],
];

function club(ctx, x, floor, unit, time) {
  jumper(ctx, x - unit * 0.14, floor, unit * 0.46, time, 1.5);
  const [cx, height] = [x + unit * 0.62, unit * 0.5]; // the coach, at the side of the bed
  ctx.strokeStyle = INK;
  ctx.fillStyle = INK;
  ctx.lineWidth = unit * 0.045;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.arc(cx, floor - height, unit * 0.06, 0, 7);
  ctx.fill();
  for (const points of COACH) {
    ctx.beginPath();
    points.forEach(([dx, dy], k) => ctx[k ? 'lineTo' : 'moveTo'](cx + dx * height, floor - dy * height));
    ctx.stroke();
  }
}

function arena(ctx, x, floor, unit, time) {
  people(ctx, x, floor - unit * 0.62, unit * 1.9, 3, '#2a5bf0', time);
  jumper(ctx, x, floor, unit * 0.52, time, 1.8);
}
const DRAWN = [park, club, arena];

export function pathScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const top = phone ? Math.max(H * 0.42, 300) : 0;
  const box = phone ? { x: 0, w: W, floor: H - TAB_BAR - 16 } : { x: W * 0.5, w: W * 0.5, floor: H * 0.88 };
  const unit = Math.min(box.w * 0.46, (box.floor - top) * 0.62);
  const now = still ? 0.7 : time;
  const walk = ease(part(q, 0.8, 1.15)) + ease(part(q, 1.8, 2.15));
  // the last text brings the three places together
  const all = ease(part(q, 2.85, 3.3));
  ctx.fillStyle = '#fffaf4';
  ctx.fillRect(0, 0, W, H);
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, top, box.w, H - top);
  ctx.clip();
  PLACES.forEach((place, k) => {
    const wide = mix(box.w, box.w / 3, all);
    const left = box.x + mix((k - walk) * box.w, (k * box.w) / 3, all);
    if (left > box.x + box.w || left + wide < box.x) return;
    ctx.save();
    ctx.beginPath();
    ctx.rect(left, top, wide + 1, H - top);
    ctx.clip();
    ctx.fillStyle = place.sky;
    ctx.fillRect(left, top, wide + 1, H - top);
    const middle = left + wide / 2;
    const size = unit * mix(1, 0.4, all);
    if (k === 2) sunAndRays(ctx, W, H, middle, box.floor - size * 0.9, 0.8, now);
    ctx.fillStyle = place.ground;
    ctx.fillRect(left, box.floor - size * 0.08, wide + 1, H);
    DRAWN[k](ctx, middle, box.floor, size, now);
    ctx.restore();
  });
  ctx.restore();
}

export function everyoneDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#b9ecd9';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const columns = 3;
  const wide = (phone ? W : W * 0.48) / columns;
  for (let k = 0; k < columns * 2; k += 1) {
    const x = (phone ? 0 : W * 0.5) + ((k % columns) + 0.5) * wide;
    const y = H * (k < columns ? (phone ? 0.64 : 0.48) : 0.88);
    jumper(ctx, x, y, wide * 0.34, still ? 0.7 : time + k * 0.41, 1.3 + (k % 4) * 0.12);
  }
}
