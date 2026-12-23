// The changes of the rules, one card for each year, pile up over the athlete until there is almost nothing left to see.
import { RED, ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow } from './tools.js';

const PAPERS = ['#fffaf4', '#ffe9a8', '#ffc1cf', '#fffaf4', '#d9c8ff', '#b9ecd9'];
// where each card lands: from the middle of the drawing, in parts of its size, and its turn in degrees
const SPOTS = [
  [-0.2, -0.33, -6], [0.24, -0.2, 5], [-0.24, -0.04, 4], [0.2, 0.1, -5], [-0.16, 0.24, -3], [0.2, 0.34, 6], [0, -0.12, -4],
  [-0.04, 0.12, 3], [0.05, -0.02, -7],
];

function card(ctx, x, y, width, turn, colour, change) {
  const height = width * 0.46;
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate((turn * Math.PI) / 180);
  ctx.fillStyle = 'rgba(10, 15, 60, 0.18)';
  ctx.fillRect(-width / 2 + 5, -height / 2 + 7, width, height);
  ctx.fillStyle = colour;
  ctx.fillRect(-width / 2, -height / 2, width, height);
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = RED;
  ctx.font = `italic 900 ${Math.round(width * 0.24)}px 'Barlow Condensed', sans-serif`;
  ctx.fillText(change.year, -width * 0.43, height * 0.06);
  ctx.fillStyle = '#0a0f3c';
  ctx.font = `600 ${Math.round(width * 0.07)}px 'Inter Tight', sans-serif`;
  ctx.fillText(change.short, -width * 0.43, height * 0.32, width * 0.86);
  ctx.restore();
}

export function changesScene(changes) {
  return (ctx, W, H, q, time) => {
    const phone = narrow(W);
    ctx.fillStyle = '#bfe3ff';
    ctx.fillRect(0, 0, W, H);
    const top = phone ? Math.max(H * 0.42, 300) : 90;
    const floor = phone ? H - TAB_BAR - 12 : H * 0.9;
    const x = phone ? W / 2 : W * 0.74;
    const size = Math.min((floor - top) * 0.45, W * (phone ? 0.4 : 0.22));
    jumper(ctx, x, floor, size, still ? 0.7 : time, 1.8);
    const middle = (top + floor) / 2;
    const width = Math.min((floor - top) * 0.62, W * (phone ? 0.56 : 0.24));
    const gone = part(q, 2.95, 3.5);
    changes.forEach((change, k) => {
      const [dx, dy, turn] = SPOTS[k % SPOTS.length];
      const arrives = ease(part(q, 0.95 + k * 0.1, 1.2 + k * 0.1));
      if (arrives === 0) return;
      const leaves = ease(part(gone, k * 0.05, k * 0.05 + 0.55)) * H * 1.3;
      const y = mix(-width, middle + dy * (floor - top) * 0.86, arrives) + leaves;
      ctx.globalAlpha = phone ? part(y, top - width * 0.1, top + width * 0.14) : 1; // on a phone the words are above
      card(ctx, x + dx * width * 1.1, y, width, turn + leaves * 0.03, PAPERS[k % PAPERS.length], change);
    });
    ctx.globalAlpha = 1;
  };
}
