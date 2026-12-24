// The things the gymnast is compared with, printed like the athletes: ink outline, flat colour, halftone shade.
import { eras, INK, PAPER, RED } from '../../anim/pen.js';

const FUR = '#f6b93b';
const PATCH = '#a8551b';
const FONT = "'Barlow Condensed', sans-serif";

export function words(ctx, text, x, y, size, { align = 'left', color = INK, big = false } = {}) {
  ctx.font = big ? `italic 900 ${size}px ${FONT}` : `700 ${size}px ${FONT}`;
  ctx.textAlign = align;
  ctx.fillStyle = color;
  ctx.fillText(text, x, y);
}

// x = middle of the body, floor = the ground, unit = pixels of one metre; 5.7 m tall, looking to the right
export function giraffe(ctx, x, floor, unit) {
  const at = (points) => points.map(([px, py, r]) => [x + px * unit, floor - py * unit, r * unit]);
  const edge = Math.max(1.5, unit * 0.03);
  const part = (points, fill) => {
    const list = at(points);
    eras.limb(ctx, list.map(([a, b, r]) => [a, b, r + edge]), INK);
    eras.limb(ctx, list, fill);
  };
  const legs = (shift, fill) => {
    part([[-0.62 + shift, 2.3, 0.24], [-0.7 + shift, 1.25, 0.1], [-0.62 + shift, 0.2, 0.07], [-0.58 + shift, 0.07, 0.08]], fill);
    part([[0.55 + shift, 2.2, 0.2], [0.56 + shift, 1.2, 0.1], [0.55 + shift, 0.2, 0.07], [0.6 + shift, 0.07, 0.08]], fill);
  };
  part([[-0.92, 2.6, 0.05], [-1.06, 2.0, 0.035], [-1.04, 1.65, 0.07]], PATCH);
  legs(0.2, '#d99a2b');
  part([[-0.6, 2.45, 0.4], [0.1, 2.6, 0.46], [0.55, 2.7, 0.42]], FUR);
  part([[0.62, 2.85, 0.36], [0.95, 3.8, 0.2], [1.18, 4.85, 0.14]], FUR);
  legs(0, FUR);
  // the shoulder covers the seam between body, neck and legs
  eras.limb(ctx, at([[-0.6, 2.4, 0.36], [0.5, 2.65, 0.38], [0.66, 3.0, 0.3]]), FUR);
  part([[1.2, 5.25, 0.03], [1.16, 5.6, 0.05]], INK);
  part([[1.06, 5.12, 0.08], [0.86, 5.2, 0.03]], FUR);
  part([[1.2, 5.05, 0.17], [1.58, 4.83, 0.11]], FUR);
  eras.limb(ctx, at([[1.56, 4.83, 0.1], [1.62, 4.8, 0.085]]), PAPER);
  eras.limb(ctx, at([[1.28, 5.1, 0.032]]), INK);
  const patches = [
    [-0.66, 2.5, 0.15], [-0.3, 2.66, 0.14], [-0.35, 2.3, 0.12], [0.04, 2.78, 0.13], [0.02, 2.4, 0.15], [0.38, 2.6, 0.15],
    [0.62, 2.95, 0.13], [0.72, 2.55, 0.1], [0.72, 3.35, 0.11], [0.9, 3.62, 0.09], [0.92, 4.02, 0.09],
    [1.06, 4.32, 0.07], [1.08, 4.66, 0.06],
    [-0.68, 1.95, 0.09], [0.56, 1.9, 0.08],
  ];
  for (const [px, py, r] of patches) {
    ctx.beginPath();
    for (let k = 0; k < 6; k++) {
      const turn = (k / 6) * Math.PI * 2 + px * 9;
      const far = r * unit * (k % 2 ? 1.1 : 0.88);
      ctx.lineTo(x + px * unit + Math.cos(turn) * far, floor - py * unit + Math.sin(turn) * far);
    }
    ctx.closePath();
    ctx.fillStyle = PATCH;
    ctx.fill();
  }
}

function box(ctx, x, y, width, height, round, fill, edge) {
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, round);
  ctx.fillStyle = fill;
  ctx.fill();
  if (!edge) return;
  ctx.lineWidth = edge;
  ctx.strokeStyle = INK;
  ctx.stroke();
}

// a double-decker seen from the front: 2.5 m wide, 4.4 m tall
export function bus(ctx, x, floor, unit) {
  const edge = Math.max(1.5, unit * 0.05);
  const put = (left, top, width, height, round, fill, line = edge) =>
    box(ctx, x + left * unit, floor - top * unit, width * unit, height * unit, round * unit, fill, line);
  put(-1.05, 0.5, 0.36, 0.5, 0.06, INK);
  put(0.69, 0.5, 0.36, 0.5, 0.06, INK);
  put(-1.25, 4.4, 2.5, 4.15, 0.24, RED);
  put(-1.05, 4.1, 2.1, 1.05, 0.12, '#dff0ff');
  put(-0.8, 2.86, 1.6, 0.36, 0.06, INK, 0);
  put(-1.05, 2.3, 2.1, 1.15, 0.12, '#dff0ff');
  put(-1.02, 0.86, 0.32, 0.22, 0.1, '#ffe57a');
  put(0.7, 0.86, 0.32, 0.22, 0.1, '#ffe57a');
  put(-0.5, 0.82, 1, 0.2, 0.04, PAPER);
  ctx.beginPath();
  ctx.moveTo(x, floor - 2.3 * unit);
  ctx.lineTo(x, floor - 1.15 * unit);
  ctx.stroke();
  words(ctx, '10 JUMPS', x, floor - 2.59 * unit, unit * 0.27, { align: 'center', color: '#ffe57a' });
}

export function roadSign(ctx, x, floor, unit, limit) {
  ctx.fillStyle = INK;
  ctx.fillRect(x - unit * 0.05, floor - unit * 2.2, unit * 0.1, unit * 2.2);
  for (const [radius, fill] of [[0.74, INK], [0.71, RED], [0.52, '#fff']]) {
    ctx.beginPath();
    ctx.arc(x, floor - unit * 2.6, unit * radius, 0, 7);
    ctx.fillStyle = fill;
    ctx.fill();
  }
  words(ctx, String(limit), x - unit * 0.02, floor - unit * 2.34, unit * 0.74, { align: 'center', big: true });
}

export function radar(ctx, x, top, unit, value, limit) {
  box(ctx, x - unit * 1.1, top, unit * 2.2, unit * 1.75, unit * 0.14, INK);
  const color = value > limit ? '#ff5b84' : '#ffe57a';
  words(ctx, String(Math.round(value)), x, top + unit * 1.18, unit * 1.3, { align: 'center', big: true, color });
  words(ctx, 'km/h', x, top + unit * 1.55, unit * 0.32, { align: 'center', color: '#fff' });
}

export function record(ctx, x, y, radius, turn) {
  const disc = (r, fill) => {
    ctx.beginPath();
    ctx.arc(0, 0, radius * r, 0, 7);
    ctx.fillStyle = fill;
    ctx.fill();
  };
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(turn);
  disc(1, INK);
  ctx.strokeStyle = '#46507f';
  ctx.lineWidth = 1;
  for (let ring = 0.46; ring < 0.97; ring += 0.07) {
    ctx.beginPath();
    ctx.arc(0, 0, radius * ring, 0, 7);
    ctx.stroke();
  }
  ctx.fillStyle = '#ffffff38';
  for (const from of [0.2, Math.PI + 0.2]) {
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, radius * 0.97, from, from + 0.34);
    ctx.fill();
  }
  disc(0.36, RED);
  words(ctx, '33', 0, -radius * 0.1, radius * 0.24, { align: 'center', big: true, color: '#fff' });
  disc(0.04, PAPER);
  ctx.restore();
}
