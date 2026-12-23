// A routine is ten squares. The red ones are triple somersaults: a few at first, all of them in the end.
import { INK, RED, clamp, ease, eras, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { LOOK, TAB_BAR, narrow, salto } from './tools.js';

const JUMPS = 10;
const QUIET = '#c3d2f6';

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.52, y: 110, w: W * 0.43, h: H - 200 };
  const top = Math.max(H * 0.42, 300);
  return { x: 22, y: top, w: W - 44, h: H - top - TAB_BAR - 84 };
}

// one column for each year, filled from the bed up
function columns(ctx, steps, box, q) {
  const wide = box.w / steps.length;
  const tall = box.h / JUMPS;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  ctx.font = `italic 900 ${Math.round(Math.min(wide * 0.42, 34))}px 'Barlow Condensed', sans-serif`;
  steps.forEach((step, k) => {
    const last = k === steps.length - 1;
    const start = last ? 0.95 : 0.1 + k * 0.12;
    const full = step.triples * ease(part(q, start, start + (last ? 0.45 : 0.3)));
    for (let jump = 0; jump < JUMPS; jump += 1) {
      const filled = clamp(full - jump);
      const y = box.y + box.h - (jump + 1) * tall;
      ctx.fillStyle = QUIET;
      ctx.fillRect(box.x + k * wide + wide * 0.08, y + tall * 0.08, wide * 0.84, tall * 0.84);
      ctx.fillStyle = RED;
      ctx.fillRect(box.x + k * wide + wide * 0.08, y + tall * (0.92 - 0.84 * filled), wide * 0.84, tall * 0.84 * filled);
    }
    ctx.fillStyle = INK;
    ctx.fillText(step.year, box.x + (k + 0.5) * wide, box.y + box.h + 6);
  });
  ctx.textAlign = 'start';
}

// the ten jumps of the routine, each one at its own moment
function routine(ctx, box, show, keep, time) {
  const across = box.w > box.h * 1.1 ? 5 : 4;
  const rows = Math.ceil(JUMPS / across);
  const [wide, tall] = [box.w / across, box.h / rows];
  for (let k = 0; k < JUMPS; k += 1) {
    const grow = ease(part(show, k * 0.06, k * 0.06 + 0.4));
    const row = Math.floor(k / across);
    const inRow = Math.min(across, JUMPS - row * across);
    const x = box.x + box.w / 2 + ((k % across) - (inRow - 1) / 2) * wide;
    const y = box.y + (row + 0.5) * tall;
    const side = Math.min(wide, tall) * 0.92 * grow;
    ctx.fillStyle = keep > k / JUMPS ? '#ffd27a' : RED;
    ctx.fillRect(x - side / 2, y - side / 2, side, side);
    if (grow < 0.6) continue;
    const { turn, pose } = salto(still ? 0.42 : (time / 1.8 + k * 0.13) % 1, 3, k % 3 ? 'tuck' : 'pike');
    eras.athlete(ctx, x, y, side * 0.62, turn, pose, { ...LOOK, top: '#1f4fd8' });
  }
}

export function triplesScene(steps) {
  return (ctx, W, H, q, time) => {
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const box = area(W, H);
    const show = part(q, 1.9, 2.6);
    ctx.globalAlpha = 1 - ease(part(show, 0, 0.3));
    if (show < 0.3) columns(ctx, steps, box, q);
    ctx.globalAlpha = 1;
    if (show > 0) routine(ctx, box, show, part(q, 2.95, 3.5), time);
  };
}

export function perfectionDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#d9c8ff';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const x = phone ? W * 0.5 : W * 0.74;
  const size = phone ? Math.min(W * 0.36, H * 0.2) : Math.min(H * 0.3, W * 0.18);
  ctx.strokeStyle = '#fffaf4';
  ctx.lineWidth = size * 0.05;
  for (let k = 1; k <= 3; k += 1) { // the target: high and in the centre
    ctx.beginPath();
    ctx.arc(x, H * (phone ? 0.62 : 0.46), size * mix(0.3, 1.1, k / 3), 0, 7);
    ctx.stroke();
  }
  jumper(ctx, x, H * 0.86, size, still ? 0.7 : time, 1.8);
}
