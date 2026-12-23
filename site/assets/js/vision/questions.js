// The questions: who is already there has colour, who is missing is only a shadow. At the end the papers wait and the sport goes first.
import { INK, PAPER, RED, ease, eras, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { NIGHT, TAB_BAR, colourAt, narrow, salto } from './tools.js';

const TOPS = [RED, '#ffb000', '#1f8fff'];

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.52, y: 100, w: W * 0.42, h: H - 130 };
  const top = Math.max(H * 0.42, 300);
  return { x: 18, y: top, w: W - 36, h: H - top - TAB_BAR - 14 };
}

// athletes in the air on squares of light; the ones from `there` on are missing
function squad(ctx, box, { columns, count, there, together }, time, shown) {
  const lines = Math.ceil(count / columns);
  const step = Math.min(box.w / columns, box.h / lines);
  const left = box.x + (box.w - step * columns) / 2;
  const top = box.y + (box.h - step * lines) / 2;
  for (let k = 0; k < count; k += 1) {
    const missing = k >= there;
    const [x, y] = [left + ((k % columns) + 0.5) * step, top + (Math.floor(k / columns) + 0.5) * step];
    const side = step * 0.9;
    ctx.globalAlpha = shown * (missing ? 0.3 : 1);
    ctx.fillStyle = missing ? '#2a357a' : '#9cc4ff';
    ctx.fillRect(x - side / 2, y - side / 2, side, side);
    const t = still ? 0.42 : (time / 1.8 + (together ? 0 : k * 0.13)) % 1;
    const { turn, pose } = salto(t, 2, 'pike');
    eras.athlete(ctx, x, y, side * 0.68, turn, pose, { top: TOPS[k % TOPS.length] });
  }
  ctx.globalAlpha = 1;
}

// an answer that is still being written
function waiting(ctx, box, time, shown) {
  const w = Math.min(box.w * 0.86, box.h * 1.1);
  const h = w * 0.56;
  const [x, y] = [box.x + (box.w - w) / 2, box.y + (box.h - h) * 0.42];
  ctx.globalAlpha = shown;
  ctx.fillStyle = PAPER;
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, h * 0.16);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(x + w * 0.16, y + h - 2);
  ctx.lineTo(x + w * 0.32, y + h - 2);
  ctx.lineTo(x + w * 0.14, y + h * 1.24);
  ctx.fill();
  for (let k = 0; k < 3; k += 1) {
    const beat = still ? 0.6 : Math.max(0, Math.sin(time * 3 - k * 0.8));
    ctx.fillStyle = colourAt(['#c3d2f6', RED], beat);
    ctx.beginPath();
    ctx.arc(x + w * (0.3 + k * 0.2), y + h * (0.5 - beat * 0.07), h * 0.085, 0, 7);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function priority(ctx, box, time, shown) {
  const floor = box.y + box.h;
  const size = Math.min(box.h * 0.36, box.w * 0.27);
  const papers = 9;
  const [wide, thick] = [box.w * 0.24, Math.min(box.h * 0.035, 16)];
  for (let k = 0; k < papers; k += 1) { // the rules, in a pile that waits at the side
    const land = ease(part(shown, k * 0.06, k * 0.06 + 0.3));
    const slide = Math.sin(k * 2.4) * wide * 0.07;
    ctx.fillStyle = k % 2 ? '#fffaf4' : '#dfe6f7';
    ctx.fillRect(box.x + slide, mix(box.y - 60, floor - (k + 1) * thick * 1.12, land), wide, thick);
  }
  jumper(ctx, box.x + box.w * 0.65, floor - size * 0.12, size, still ? 0.7 : time, 1.8);
}

const SQUADS = [
  { columns: 5, count: 25, there: 16 }, { columns: 2, count: 2, there: 1, together: true }, { columns: 2, count: 4, there: 1 },
];

export function questionsScene(ctx, W, H, q, time) {
  ctx.fillStyle = colourAt([NIGHT, '#ffd98f'], ease(part(q, 3.85, 4.1)));
  ctx.fillRect(0, 0, W, H);
  const box = area(W, H);
  const shownAt = (k) => Math.min(k ? part(q, k - 0.05, k + 0.1) : 1, 1 - part(q, k + 0.85, k + 0.95));
  SQUADS.forEach((one, k) => {
    // the ones who are missing arrive for a moment, to show how it would look
    const there = one.there + Math.round((one.count - one.there) * part(q, k + 0.4, k + 0.7));
    if (shownAt(k) > 0) squad(ctx, box, { ...one, there }, time, shownAt(k));
  });
  if (shownAt(3) > 0) waiting(ctx, box, time, shownAt(3));
  if (q > 3.95) priority(ctx, box, time, part(q, 3.95, 4.6));
}

export function olympicsDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffb38a';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const [left, w] = phone ? [16, W - 32] : [W * 0.52, W * 0.43];
  const floor = H * 0.98;
  [[0.5, 0.42, 1], [0.17, 0.27, 2], [0.83, 0.18, 3]].forEach(([at, tall, place]) => { // more people on every step
    const [x, h, wide] = [left + w * at, H * tall * (phone ? 0.62 : 1), w * 0.32];
    ctx.fillStyle = [RED, '#1f4fd8', INK][place - 1];
    ctx.fillRect(x - wide / 2, floor - h, wide, H);
    jumper(ctx, x, floor - h - wide * 0.03, wide * 0.42, still ? 0.7 : time + place * 0.4, 1.7);
  });
}
