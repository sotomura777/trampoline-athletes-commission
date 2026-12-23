// What a plan is made of: numbers with a target, somebody who tells people about the sport, and one circuit around the world.
import { INK, PAPER, RED, ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { NIGHT, TAB_BAR, colourAt, narrow } from './tools.js';

const YEARS = [0.22, 0.3, 0.34, 0.47, 0.62, 0.84]; // the shape of a growth, not real numbers
const TARGET = 0.76;
const HAPPY = ['#ffd27a', '#8fd6bd', '#ff9db3', '#9cc4ff'];
const STOPS = [[-0.62, -0.2], [-0.3, 0.28], [-0.12, -0.5], [0.16, 0.05], [0.3, 0.56], [0.52, -0.34], [0.7, 0.14]];

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.53, y: 110, w: W * 0.4, h: H - 160 };
  const top = Math.max(H * 0.42, 300);
  return { x: 22, y: top, w: W - 44, h: H - top - TAB_BAR - 16 };
}

function target(ctx, box, show) {
  const wide = box.w / YEARS.length;
  YEARS.forEach((height, k) => {
    const tall = box.h * height * ease(part(show, k * 0.1, k * 0.1 + 0.3));
    ctx.fillStyle = height > TARGET ? RED : '#9db2ea';
    ctx.fillRect(box.x + k * wide, box.y + box.h - tall, wide * 0.84, tall);
  });
  ctx.strokeStyle = INK;
  ctx.lineWidth = 4;
  ctx.setLineDash([14, 10]);
  ctx.beginPath();
  ctx.moveTo(box.x, box.y + box.h * (1 - TARGET));
  ctx.lineTo(box.x + box.w, box.y + box.h * (1 - TARGET));
  ctx.stroke();
  ctx.setLineDash([]);
}

// waves leave the trampoline and reach more and more people
function spread(ctx, box, show, time) {
  const [cx, cy] = [box.x + box.w / 2, box.y + box.h / 2];
  const far = Math.hypot(box.w, box.h) / 2;
  const reach = far * mix(0.35, 1.05, show);
  const step = Math.min(box.w, box.h) / 11;
  for (let k = 0; k < 3; k += 1) {
    const wave = still ? (k + 1) / 3 : (time * 0.35 + k / 3) % 1;
    ctx.globalAlpha = (1 - wave) * 0.7;
    ctx.strokeStyle = RED;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(cx, cy, reach * wave, 0, 7);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
  let person = 0;
  for (let y = box.y + step / 2; y < box.y + box.h; y += step) {
    for (let x = box.x + step / 2; x < box.x + box.w; x += step) {
      person += 1;
      const away = Math.hypot(x - cx, y - cy);
      if (away < step * 3.2) continue;
      const lift = away < reach && !still ? Math.max(0, Math.sin(time * 5 + person * 1.7)) * step * 0.15 : 0;
      ctx.fillStyle = away < reach ? HAPPY[(person * 7) % 4] : '#1c2560';
      ctx.beginPath();
      ctx.arc(x, y - lift, step * 0.3, 0, 7);
      ctx.fill();
    }
  }
  jumper(ctx, cx, cy + step * 1.7, step * 2.5, still ? 0.7 : time, 1.8);
}

function world(ctx, box, show) {
  const radius = Math.min(box.w, box.h) * 0.48;
  const [cx, cy] = [box.x + box.w / 2, box.y + box.h / 2];
  ctx.fillStyle = '#1f4fd8';
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, 7);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255, 250, 244, 0.3)';
  ctx.lineWidth = 2;
  for (const part3 of [0.35, 0.72]) {
    ctx.beginPath();
    ctx.ellipse(cx, cy, radius * part3, radius, 0, 0, 7);
    ctx.stroke();
    for (const side of [-1, 1]) {
      const half = radius * Math.sqrt(1 - (part3 * 0.8) ** 2);
      ctx.beginPath();
      ctx.moveTo(cx - half, cy + side * radius * part3 * 0.8);
      ctx.lineTo(cx + half, cy + side * radius * part3 * 0.8);
      ctx.stroke();
    }
  }
  const done = show * (STOPS.length - 1);
  const at = (k) => [cx + STOPS[k][0] * radius, cy + STOPS[k][1] * radius];
  ctx.strokeStyle = RED;
  ctx.lineWidth = radius * 0.035;
  ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(...at(0));
  for (let k = 1; k < STOPS.length; k += 1) {
    const t = part(done, k - 1, k);
    const [from, to] = [at(k - 1), at(k)];
    if (t > 0) ctx.lineTo(mix(from[0], to[0], t), mix(from[1], to[1], t));
  }
  ctx.stroke();
  STOPS.forEach((_, k) => {
    ctx.fillStyle = done >= k ? '#ffd27a' : PAPER;
    ctx.beginPath();
    ctx.arc(...at(k), radius * (done >= k ? 0.075 : 0.045), 0, 7);
    ctx.fill();
  });
}

export function roadScene(ctx, W, H, q, time) {
  ctx.fillStyle = q < 1.5 ? colourAt(['#fffaf4', NIGHT], part(q, 0.88, 1.02)) : colourAt([NIGHT, '#b9ecd9'], part(q, 1.88, 2.02));
  ctx.fillRect(0, 0, W, H);
  const box = area(W, H);
  if (q < 0.92) target(ctx, box, part(q, 0, 0.7));
  else if (q >= 0.98 && q < 1.92) spread(ctx, box, ease(part(q, 1, 1.7)), time);
  else if (q >= 1.98) world(ctx, box, part(q, 2.05, 2.75));
}
