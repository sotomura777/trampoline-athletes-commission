// The light: a small beam that opens until the whole hall is lit. The sun with rays is also behind the end of the jump.
import { RED, ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { NIGHT, narrow, print } from './tools.js';

export function sunAndRays(ctx, W, H, x, y, strength, time) {
  if (strength <= 0) return;
  ctx.save();
  ctx.globalAlpha = strength * 0.5;
  ctx.fillStyle = '#ffe9c4';
  const far = Math.hypot(W, H);
  for (let k = 0; k < 14; k += 1) {
    const angle = (k / 14) * Math.PI * 2 + time * 0.04;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(angle) * far, y + Math.sin(angle) * far);
    ctx.lineTo(x + Math.cos(angle + 0.2) * far, y + Math.sin(angle + 0.2) * far);
    ctx.fill();
  }
  ctx.globalAlpha = strength;
  ctx.fillStyle = '#fff1cc';
  ctx.beginPath();
  ctx.arc(x, y, Math.min(W, H) * 0.36, 0, 7);
  ctx.fill();
  ctx.restore();
}


export function lightScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const x = phone ? W / 2 : W * 0.72;
  const y = H * (phone ? 0.72 : 0.56);
  ctx.fillStyle = NIGHT;
  ctx.fillRect(0, 0, W, H);
  const start = Math.min(W, H) * 0.13;
  const radius = start + ease(part(q, 0.3, 1)) * Math.min(W, H) * 0.24 + ease(part(q, 1.6, 2.4)) * Math.hypot(W, H);
  const sway = (1 - part(q, 0, 0.7)) * Math.sin(time * 1.1) * W * 0.09;
  const beam = 1 - part(q, 1.6, 2.1);
  if (beam > 0) {
    ctx.globalAlpha = 0.16 * beam;
    ctx.fillStyle = '#ffe9c4';
    ctx.beginPath();
    ctx.moveTo(x - 16, -20);
    ctx.lineTo(x + 16, -20);
    ctx.lineTo(x + sway + radius, y);
    ctx.lineTo(x + sway - radius, y);
    ctx.fill();
    ctx.globalAlpha = 1;
  }
  ctx.save();
  ctx.beginPath();
  ctx.arc(x + sway, y, radius, 0, 7);
  ctx.clip();
  ctx.fillStyle = '#ffd98f';
  ctx.fillRect(0, 0, W, H);
  sunAndRays(ctx, W, H, x, y, 0.9, time);
  const front = H * (phone ? 0.95 : 0.9);
  const people = ease(part(q, 1, 1.7));
  if (!phone) print(ctx, 'portrait', x - W * 0.09, mix(H * 1.5, H * 0.66, people), Math.min(H * 0.8, W * 0.5), RED);
  const place = phone ? x : x + W * 0.13;
  jumper(ctx, place, front, phone ? W * 0.36 : Math.min(H * 0.32, W * 0.2), still ? 0.7 : time, 1.8);
  ctx.restore();
}
