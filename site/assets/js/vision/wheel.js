// The papers of the rules go round and round an athlete who stays in the same place. Then the wheel opens and becomes a way up.
import { INK, RED, ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, colourAt, narrow } from './tools.js';

const PAPERS = 12;
const USEFUL = [0, 2, 3, 5, 7, 8, 10, 11]; // the ones that lead to the goal

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.52, y: 100, w: W * 0.42, h: H - 140 };
  const top = Math.max(H * 0.42, 300);
  return { x: 22, y: top, w: W - 44, h: H - top - TAB_BAR - 16 };
}

function paper(ctx, x, y, size, turn, colour) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(turn);
  ctx.fillStyle = colour;
  ctx.fillRect(-size * 0.38, -size / 2, size * 0.76, size);
  ctx.fillStyle = 'rgba(10, 15, 60, 0.4)';
  for (let k = 0; k < 4; k += 1) ctx.fillRect(-size * 0.25, size * (-0.3 + k * 0.17), size * (k === 3 ? 0.3 : 0.5), size * 0.05);
  ctx.restore();
}

function flag(ctx, x, y, size, time) {
  ctx.fillStyle = INK;
  ctx.fillRect(x, y - size, size * 0.06, size);
  const wave = still ? 0 : Math.sin(time * 4) * size * 0.05;
  ctx.fillStyle = RED;
  ctx.beginPath();
  ctx.moveTo(x + size * 0.06, y - size);
  ctx.quadraticCurveTo(x + size * 0.35, y - size * 0.95 + wave, x + size * 0.66, y - size * 0.76);
  ctx.quadraticCurveTo(x + size * 0.35, y - size * 0.62 - wave, x + size * 0.06, y - size * 0.5);
  ctx.fill();
}

export function wheelScene(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffe1a6';
  ctx.fillRect(0, 0, W, H);
  const box = area(W, H);
  const [cx, cy, radius] = [box.x + box.w / 2, box.y + box.h / 2, Math.min(box.w, box.h) * 0.43];
  const open = ease(part(q, 1.9, 2.4));
  const chosen = ease(part(q, 2.95, 3.4));
  const spin = still ? 0 : time * mix(0.25, 1, part(q, 0.8, 1.1));
  const size = radius * mix(0.36, 0.3, open);
  for (let k = 0; k < PAPERS; k += 1) {
    const angle = (k / PAPERS) * Math.PI * 2 + spin;
    const along = (k + 0.5) / PAPERS;
    const round = { x: cx + Math.cos(angle) * radius, y: cy + Math.sin(angle) * radius };
    const way = { x: box.x + box.w * (0.04 + along * 0.74), y: box.y + box.h * (0.95 - along ** 1.4 * 0.58) };
    const away = USEFUL.includes(k) ? 0 : chosen;
    ctx.globalAlpha = 1 - away * 0.85;
    const colour = colourAt(['#fffaf4', USEFUL.includes(k) ? '#8fd6bd' : '#c9c2b4'], chosen);
    const fall = away * box.h * 0.12;
    paper(ctx, mix(round.x, way.x, open), mix(round.y, way.y, open) + fall, size, mix(angle + Math.PI / 2, 0.25, open), colour);
  }
  ctx.globalAlpha = open;
  if (open > 0) flag(ctx, box.x + box.w * 0.8, box.y + box.h * 0.38, Math.min(box.h * 0.3, box.w * 0.3), time);
  ctx.globalAlpha = 1;
  const small = mix(radius * 0.62, radius * 0.4, open);
  jumper(ctx, mix(cx, box.x + box.w * 0.24, open), mix(cy + radius * 0.5, box.y + box.h * 0.5, open), small, still ? 0.7 : time, 1.6);
}

export function planDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffe1a6';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const [left, w, floor] = phone ? [20, W - 40, H * 0.94] : [W * 0.52, W * 0.42, H * 0.9];
  const tall = H * (phone ? 0.36 : 0.56);
  const size = Math.min(w / 8, H * 0.1);
  for (let k = 0; k < 8; k += 1) {
    const along = (k + 0.5) / 8;
    const lift = still ? 0 : Math.max(0, Math.sin(time * 2 - k * 0.6)) * size * 0.25;
    const y = floor - along ** 1.4 * tall * 0.62 - lift;
    paper(ctx, left + w * along * 0.78, y, size * 0.9, 0.25, k % 2 ? '#fffaf4' : '#8fd6bd');
  }
  flag(ctx, left + w * 0.8, floor - tall * 0.62, Math.min(tall * 0.42, w * 0.3), time);
}
