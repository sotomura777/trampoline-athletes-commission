// The small signs of the other disciplines, drawn in a square from -1 to 1, and the small trampoline that never stops.
import { eras } from '../anim/pen.js';
import { BED, LOOK, salto } from './tools.js';

const { athlete, bed } = eras;

function line(c, from, to, thick = 1) {
  c.save();
  c.lineWidth *= thick;
  c.beginPath();
  c.moveTo(...from);
  c.lineTo(...to);
  c.stroke();
  c.restore();
}

function circle(c, x, y, r, filled = false) {
  c.beginPath();
  c.arc(x, y, r, 0, 7);
  if (filled) c.fill();
  else c.stroke();
}

function handle(c, x) {
  c.beginPath();
  c.arc(x, -0.2, 0.15, Math.PI, 0);
  c.stroke();
}

function person(c, x, floor) {
  circle(c, x, floor - 0.78, 0.13, true);
  line(c, [x, floor - 0.6], [x, floor - 0.05], 1.6);
  line(c, [x - 0.28, floor - 0.62], [x + 0.28, floor - 0.62]);
}

const SIGNS = {
  rings(c) {
    for (const x of [-0.35, 0.35]) {
      line(c, [x, -1], [x, 0.05]);
      circle(c, x, 0.27, 0.22);
    }
  },
  beam(c) {
    line(c, [-0.9, -0.05], [0.9, -0.05], 2);
    line(c, [-0.6, 0], [-0.75, 0.7]);
    line(c, [0.6, 0], [0.75, 0.7]);
  },
  bars(c) {
    line(c, [-0.9, -0.3], [0.5, -0.3]);
    line(c, [-0.5, 0.05], [0.9, 0.05]);
    for (const [x, y] of [[-0.75, -0.3], [0.35, -0.3], [-0.35, 0.05], [0.75, 0.05]]) line(c, [x, y], [x, 0.75]);
  },
  horse(c) {
    c.beginPath();
    c.roundRect(-0.85, -0.2, 1.7, 0.42, 0.2);
    c.fill();
    handle(c, -0.25);
    handle(c, 0.25);
    line(c, [-0.5, 0.2], [-0.7, 0.8]);
    line(c, [0.5, 0.2], [0.7, 0.8]);
  },
  hoop: (c) => circle(c, 0, 0, 0.72),
  ball: (c) => circle(c, 0, 0, 0.5, true),
  clubs(c) {
    for (const side of [-1, 1]) {
      line(c, [side * -0.45, 0.65], [side * 0.3, -0.35]);
      c.beginPath();
      c.ellipse(side * 0.42, -0.5, 0.17, 0.32, side * 0.64, 0, 7);
      c.fill();
    }
  },
  ribbon(c) {
    c.beginPath();
    c.moveTo(-0.85, 0.7);
    for (let k = 0; k <= 40; k += 1) c.lineTo(-0.6 + k * 0.036, 0.35 - k * 0.02 + Math.sin(k * 0.62) * 0.27);
    c.stroke();
  },
  pyramid(c) {
    person(c, -0.4, 0.75);
    person(c, 0.4, 0.75);
    person(c, 0, -0.15);
  },
  wall(c) {
    c.strokeRect(-0.8, 0.1, 0.7, 0.65);
    c.strokeRect(-0.1, -0.5, 0.9, 1.25);
  },
};
export const NAMES = Object.keys(SIGNS);

export function sign(ctx, name, x, y, size, colour) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(size, size);
  Object.assign(ctx, { fillStyle: colour, strokeStyle: colour, lineWidth: 0.12, lineCap: 'round', lineJoin: 'round' });
  SIGNS[name](ctx);
  ctx.restore();
}

// a small trampoline with somebody who jumps on it all the time
export function jumper(ctx, x, y, size, time, period = 1.5) {
  const t = (time / period) % 1;
  const width = size * 1.9;
  const spot = bed(ctx, x, y, width, { ...BED, fine: 18, depth: 0.26, leg: 0.14, dip: Math.max(0, 1 - Math.min(t, 1 - t) * 12) })(0, 0.5);
  const { turn, pose } = salto(t, 1, 'tuck');
  athlete(ctx, x, spot[1] - size * 0.4 - size * 1.05 * 4 * t * (1 - t), size * 0.72, turn, pose, LOOK);
}
