// A phone that plays a whole trampoline routine: ten jumps in one short video, in real time.
import { ease, mix, part, still } from '../anim/pen.js';
import { NAMES, jumper, sign } from './signs.js';
import { TAB_BAR, narrow } from './tools.js';

const SECONDS = 20;
const JUMPS = 10;
const CARDS = ['#ffc1cf', '#d9c8ff', '#ffe9a8', '#b9ecd9'];

function video(ctx, box, time) {
  const now = still ? 7 : time % SECONDS;
  ctx.fillStyle = '#bfe3ff';
  ctx.fillRect(box.x, box.y, box.w, box.h);
  jumper(ctx, box.x + box.w / 2, box.y + box.h * 0.8, box.w * 0.42, now, SECONDS / JUMPS);
  const [left, wide, y] = [box.x + box.w * 0.08, box.w * 0.84, box.y + box.h * 0.93];
  const thick = Math.max(4, box.w * 0.018);
  const gap = wide * 0.012;
  for (let k = 0; k < JUMPS; k += 1) { // one piece of the bar for each jump
    const part10 = wide / JUMPS;
    ctx.fillStyle = 'rgba(10, 15, 60, 0.22)';
    ctx.fillRect(left + k * part10, y, part10 - gap, thick);
    ctx.fillStyle = '#e60046';
    ctx.fillRect(left + k * part10, y, (part10 - gap) * part((now * JUMPS) / SECONDS, k, k + 1), thick);
  }
  ctx.fillStyle = '#0a0f3c';
  ctx.textBaseline = 'alphabetic';
  ctx.font = `italic 900 ${Math.round(box.w * 0.13)}px 'Barlow Condensed', sans-serif`;
  ctx.fillText(`0:${String(Math.floor(now)).padStart(2, '0')}`, left, y - box.h * 0.02);
}

export function reelScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  ctx.fillStyle = '#ffe1a6';
  ctx.fillRect(0, 0, W, H);
  const top = phone ? Math.max(H * 0.42, 300) : 96;
  const height = (phone ? H - TAB_BAR - 14 : H - 40) - top;
  const width = Math.min(height * (phone ? 0.8 : 0.56), W * 0.8);
  const box = { x: (phone ? W / 2 : W * 0.73) - width / 2, y: top, w: width, h: height };
  const edge = width * 0.035;
  ctx.fillStyle = '#0a0f3c';
  ctx.beginPath();
  ctx.roundRect(box.x - edge, box.y - edge, box.w + edge * 2, box.h + edge * 2, width * 0.09);
  ctx.fill();
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(box.x, box.y, box.w, box.h, width * 0.06);
  ctx.clip();
  // the first text: other videos pass, then ours stays
  const stop = ease(part(q, 0.75, 1.1));
  if (stop < 1) {
    const pass = (still ? 0.2 : time * 0.7) % NAMES.length;
    for (let k = Math.floor(pass); k <= Math.floor(pass) + 1; k += 1) {
      const y = box.y + (k - pass) * box.h;
      ctx.fillStyle = CARDS[k % CARDS.length];
      ctx.fillRect(box.x, y, box.w, box.h + 1);
      sign(ctx, NAMES[k % NAMES.length], box.x + box.w / 2, y + box.h / 2, box.w * 0.27, '#0a0f3c');
    }
  }
  if (stop > 0) video(ctx, { ...box, y: mix(box.y + box.h, box.y, stop) }, time);
  ctx.restore();
}
