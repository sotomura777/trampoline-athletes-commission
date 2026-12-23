// The same trampoline in a bare hall and, a moment later, with lights, screens and full stands.
import { PAPER, RED, ease, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { NIGHT, TAB_BAR, colourAt, narrow } from './tools.js';

const HAPPY = ['#ffd27a', '#8fd6bd', '#ff9db3', '#9cc4ff'];

function beams(ctx, box, on, time) {
  for (let k = 0; k < 5; k += 1) {
    const x = box.x + box.w * (0.1 + k * 0.2);
    const sway = still ? 0 : Math.sin(time * 0.9 + k * 1.3) * box.w * 0.12;
    ctx.globalAlpha = 0.2 * on;
    ctx.fillStyle = [RED, '#ffe9c4', '#5b8cff'][k % 3];
    ctx.beginPath();
    ctx.moveTo(x - 5, box.y);
    ctx.lineTo(x + 5, box.y);
    ctx.lineTo(x + sway + box.w * 0.13, box.y + box.h);
    ctx.lineTo(x + sway - box.w * 0.13, box.y + box.h);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function screen(ctx, x, y, w, h, on, time) {
  ctx.fillStyle = colourAt(['#b9c0cf', '#1f4fd8'], on);
  ctx.fillRect(x, y, w, h * Math.max(0.02, on));
  if (on < 0.9) return;
  ctx.save();
  ctx.beginPath();
  ctx.rect(x, y, w, h);
  ctx.clip();
  jumper(ctx, x + w / 2, y + h * 0.95, Math.min(w * 0.4, h * 0.44), still ? 0.7 : time, 1.8);
  ctx.restore();
  ctx.fillStyle = RED;
  ctx.fillRect(x, y + h, w, h * 0.09);
}

function stands(ctx, x, y, w, arrived, time) {
  const [columns, lines] = [24, 3];
  const step = w / columns;
  for (let k = 0; k < columns * lines; k += 1) {
    const here = ((k * 29) % 72) / 72 < arrived;
    const lift = still || !here ? 0 : Math.max(0, Math.sin(time * 5 + k * 1.7)) * step * 0.3;
    ctx.fillStyle = here ? HAPPY[(k * 7 + (k >> 2)) % 4] : 'rgba(10, 15, 60, 0.13)';
    ctx.beginPath();
    ctx.arc(x + ((k % columns) + 0.5) * step, y + Math.floor(k / columns) * step * 0.95 - lift, step * 0.38, 0, 7);
    ctx.fill();
  }
}

export function showScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const on = ease(part(q, 0.85, 1.25));
  ctx.fillStyle = colourAt(['#dfe2ea', NIGHT], on);
  ctx.fillRect(0, 0, W, H);
  const top = phone ? Math.max(H * 0.42, 300) : 76;
  const box = phone ? { x: 0, y: top, w: W, h: H - top - TAB_BAR } : { x: W * 0.5, y: top, w: W * 0.5, h: H - top };
  if (on > 0) beams(ctx, box, on, time);
  const middle = box.x + box.w / 2;
  const w = Math.min(box.w * 0.24, box.h * 0.36);
  if (on > 0) for (const side of [-1, 1]) screen(ctx, middle + side * box.w * 0.34 - w / 2, box.y + box.h * 0.1, w, w * 0.8, on, time);
  const floor = box.y + box.h * 0.9;
  stands(ctx, box.x + box.w * 0.03, floor - box.h * 0.2, box.w * 0.94, 0.06 + on, time);
  ctx.fillStyle = colourAt(['#c3c8d4', '#0f1c6c'], on);
  ctx.fillRect(phone ? 0 : box.x, floor - box.h * 0.05, box.w, H);
  if (on > 0) {
    ctx.globalAlpha = on;
    ctx.fillStyle = PAPER;
    ctx.beginPath();
    ctx.ellipse(middle, floor, box.w * 0.34, box.h * 0.055, 0, 0, 7);
    ctx.fill();
    ctx.globalAlpha = 1;
  }
  jumper(ctx, middle, floor, Math.min(box.w * 0.27, box.h * 0.36), still ? 0.7 : time, 1.8);
}
