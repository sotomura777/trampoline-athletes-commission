// "Can you spot the trampoline?": a wall of cards that moves, with one trampoline to find. Also the door that leads there.
import { INK, ease, mix, still } from '../anim/pen.js';
import { NAMES, jumper, sign } from './signs.js';
import { narrow } from './tools.js';

const CARDS = ['#fffaf4', '#fffaf4', '#dfe8ff', '#fff0d6', '#fffaf4'];
const wall = { found: 0, box: null };
export function wallScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const left = phone ? 0 : W * 0.5;
  const top = phone ? H * 0.42 : 0;
  const columns = phone ? 4 : Math.max(4, Math.round((W - left) / 165));
  const gap = 10;
  const wide = (W - left - gap * (columns + 1)) / columns;
  const tall = wide * 1.2;
  const rows = Math.ceil((H - top) / (tall + gap)) + 2;
  const long = rows * (tall + gap);
  ctx.fillStyle = '#ffc1cf';
  ctx.fillRect(0, 0, W, H);
  ctx.save();
  ctx.beginPath();
  ctx.rect(left, top, W - left, H - top);
  ctx.clip();
  const hide = wall.found ? ease((time - wall.found) / 0.5) : 0;
  let own = null;
  for (let c = 0; c < columns; c += 1) {
    const speed = (still ? 0 : 1) * (c % 2 ? -34 : 46) * (1 + (c % 3) * 0.25);
    const moment = wall.found || time;
    for (let r = 0; r < rows; r += 1) {
      const x = left + gap + c * (wide + gap);
      const y = top - tall - gap + ((((r * (tall + gap) + moment * speed) % long) + long) % long);
      if (c === columns - 2 && r === 1) {
        own = { x, y, wide, tall };
        continue;
      }
      const k = c * 7 + r * 3;
      ctx.globalAlpha = 1 - hide * 0.86;
      ctx.fillStyle = CARDS[k % CARDS.length];
      ctx.fillRect(x, y, wide, tall);
      sign(ctx, NAMES[k % NAMES.length], x + wide / 2, y + tall / 2, wide * 0.31, INK);
    }
  }
  ctx.globalAlpha = 1;
  drawOwn(ctx, own, hide, { left, top, W, H }, time);
  ctx.restore();
}
function drawOwn(ctx, card, open, area, time) {
  const side = Math.min(area.W - area.left, area.H - area.top) * 0.78;
  const middle = [(area.left + area.W) / 2, (area.top + area.H) / 2];
  const wide = mix(card.wide, side, open);
  const tall = mix(card.tall, side, open);
  const x = mix(card.x, middle[0] - side / 2, open);
  const y = mix(card.y, middle[1] - side / 2, open);
  wall.box = { x, y, wide, tall };
  ctx.fillStyle = open ? '#bfe3ff' : '#fffaf4';
  ctx.fillRect(x, y, wide, tall);
  ctx.save();
  ctx.beginPath();
  ctx.rect(x, y, wide, tall);
  ctx.clip();
  jumper(ctx, x + wide / 2, y + tall * 0.86, Math.min(wide * 0.42, tall * 0.4), still ? 0.6 : time);
  ctx.restore();
}
function touches(x, y) {
  const { box } = wall;
  const near = 8;
  return x > box.x - near && x < box.x + box.wide + near && y > box.y - near && y < box.y + box.tall + near;
}

// The trampoline is found: by touch, by mouse or with Enter.
export function startWall(canvas, says) {
  const since = performance.now() / 1000;
  const found = () => {
    if (wall.found) return;
    wall.found = performance.now() / 1000;
    const seconds = (wall.found - since).toFixed(1);
    says.textContent = `Found in ${seconds} seconds, because you were looking for it. Most people are only scrolling by.`;
  };
  canvas.addEventListener('pointerdown', (event) => {
    if (wall.box && touches(event.offsetX, event.offsetY)) found();
  });
  canvas.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') found();
  });
}


export function doorScene(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffc1cf';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const size = phone ? W / 4 : W / 9;
  const mx = phone ? W * 0.62 : W * 0.75;
  const my = phone ? H * 0.72 : H * 0.55;
  let k = 0;
  for (let r = -2; r <= 2; r += 1) {
    for (let c = -2; c <= 2; c += 1) {
      k += 1;
      const x = mx + c * size;
      const y = my + r * size;
      if (r === 0 && c === 0) continue;
      if (y < H * (phone ? 0.5 : 0) || (!phone && x < W * 0.5)) continue;
      sign(ctx, NAMES[k % NAMES.length], x, y + (still ? 0 : Math.sin(time * 1.4 + k) * 5), size * 0.27, '#d97a92');
    }
  }
  jumper(ctx, mx, my + size * 0.42, size * 0.5, still ? 0.6 : time);
}
