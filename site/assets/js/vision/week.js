// A week in squares, one for each hour: the ones on the trampoline turn red, the others are left for a life.
import { RED, ease, mix, part } from '../anim/pen.js';
import { TAB_BAR, colourAt, narrow } from './tools.js';

const HOURS = 168;
const QUIET = '#c3d2f6';
const LIFE = ['#ffd27a', '#8fd6bd', '#ff9db3', '#9cc4ff'];

function area(W, H) {
  if (!narrow(W)) {
    const side = Math.min(W * 0.4, (H - 160) * 0.86);
    return { x: W * 0.73 - side / 2, y: H * 0.53 - side * 0.583, side, columns: 12 };
  }
  const top = Math.max(H * 0.42, 300); // below the words
  const side = Math.min(W - 44, ((H - top - TAB_BAR - 14) * 14) / 12);
  return { x: (W - side) / 2, y: top, side, columns: 14 };
}

export function weekScene(hours) {
  return (ctx, W, H, q) => {
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const { x, y, side, columns } = area(W, H);
    const step = side / columns;
    for (let k = 0; k < HOURS; k += 1) {
      const [column, row] = [k % columns, Math.floor(k / columns)];
      const ours = k < hours;
      const shown = ease(part(q * 3.2 + 1.6, row / 14, row / 14 + 1));
      const start = ours ? 0.95 + (k / hours) * 0.4 : 1.95 + ((column + row) / 26) * 0.6;
      const turned = ease(part(q, start, start + 0.12));
      const size = step * mix(0.74, 0.9, turned) * shown;
      ctx.fillStyle = colourAt([QUIET, ours ? RED : LIFE[(column * 3 + row * 5) % LIFE.length]], turned);
      ctx.fillRect(x + (column + 0.5) * step - size / 2, y + (row + 0.5) * step - size / 2, size, size);
    }
  };
}
