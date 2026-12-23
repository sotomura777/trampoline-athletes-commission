// A year in squares, one for each week. The red ones had a great competition; a league lights up many of the others.
import { RED, ease, eras, mix, part, still } from '../anim/pen.js';
import { TAB_BAR, colourAt, narrow, salto } from './tools.js';

const WEEKS = 52;
const QUIET = '#c3d2f6';
const CLUBS = ['#ffd27a', '#8fd6bd', '#ff9db3', '#9cc4ff'];
const inLeague = (week) => week % 2 === 0 && (week < 26 || week > 33); // an example, with a summer break

function grid(W, H) {
  if (!narrow(W)) {
    const step = Math.min((W * 0.42) / 8, (H - 130) / 7);
    return { x: W * 0.74 - step * 4, y: H * 0.54 - step * 3.5, step, columns: 8 };
  }
  const top = Math.max(H * 0.42, 300);
  const step = Math.min((W - 32) / 9, (H - top - TAB_BAR - 14) / 6);
  return { x: W / 2 - step * 4.5, y: top, step, columns: 9 };
}

function square(ctx, x, y, side, colour, time, look) {
  ctx.fillStyle = colour;
  ctx.fillRect(x - side / 2, y - side / 2, side, side);
  if (!look) return;
  const { turn, pose } = salto(still ? 0.42 : (time / 1.7) % 1, 2, 'tuck');
  eras.athlete(ctx, x, y, side * 0.66, turn, pose, look);
}

export function yearScene(lit) {
  return (ctx, W, H, q, time) => {
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const { x, y, step, columns } = grid(W, H);
    for (let week = 0; week < WEEKS; week += 1) {
      const great = lit.includes(week);
      const from = (great ? 0.95 : 1.95) + (week / WEEKS) * 0.5;
      const on = great || inLeague(week) ? ease(part(q, from, from + 0.12)) : 0;
      const cheer = ease(part(q, 2.95 + (week / WEEKS) * 0.3, 3.1 + (week / WEEKS) * 0.3));
      const colour = great ? RED : CLUBS[(week / 2) % CLUBS.length];
      const [cx, cy] = [x + ((week % columns) + 0.5) * step, y + (Math.floor(week / columns) + 0.5) * step];
      const beat = still ? 0 : Math.max(0, Math.sin(time * 4 - week * 0.35)) * 0.12 * cheer; // a wave of fans
      const fill = colourAt([QUIET, on ? colour : '#e4ebfd'], on || cheer);
      const side = step * (mix(0.72, 0.9, on) + (on ? beat : 0));
      square(ctx, cx, cy, side, fill, time + week * 0.37, on > 0.6 && { top: great ? '#1f4fd8' : RED });
    }
  };
}

export function allYearDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffd98f';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const [columns, rows] = phone ? [4, 3] : [5, 5];
  const top = phone ? H * 0.44 : 100;
  const step = Math.min((phone ? W - 32 : W * 0.44) / columns, (H - top - 40) / rows);
  const left = (phone ? W / 2 : W * 0.74) - (step * columns) / 2;
  const seconds = still ? 0 : time;
  for (let k = 0; k < columns * rows; k += 1) {
    const on = Math.sin(seconds * 0.7 + k * 2.4) > -0.55;
    const [cx, cy] = [left + ((k % columns) + 0.5) * step, top + (Math.floor(k / columns) + 0.5) * step];
    const colour = on ? [RED, '#fffaf4', '#1f4fd8'][k % 3] : '#ffe9bd';
    square(ctx, cx, cy, step * 0.9, colour, time + k * 0.37, on && { top: k % 3 ? RED : '#1f4fd8' });
  }
}
