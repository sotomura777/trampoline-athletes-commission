// Every athlete is a square: a row for each Olympic Games, then the two disciplines side by side, then the finalists of the Worlds.
import { INK, RED, ease, eras, mix, part, still } from '../anim/pen.js';
import { TAB_BAR, colourAt, narrow, salto } from './tools.js';

const QUIET = '#c3d2f6';
const BLUE = '#1f4fd8';

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.52, y: 110, w: W * 0.42, h: H - 190 };
  const top = Math.max(H * 0.42, 300);
  return { x: 18, y: top, w: W - 36, h: H - top - TAB_BAR - 60 };
}

function label(ctx, text, x, y, size, align = 'start') {
  ctx.fillStyle = INK;
  ctx.font = `italic 900 ${Math.round(size)}px 'Barlow Condensed', sans-serif`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x, y);
  ctx.textAlign = 'start';
}

function rows(ctx, games, box, q) {
  const most = Math.max(...games.map((one) => one.athletes));
  const tall = box.h / games.length;
  const size = Math.min(tall * 0.62, 30);
  const start = box.x + size * 2.1;
  const wide = (box.x + box.w - start) / most;
  games.forEach((one, row) => {
    const from = row ? 0.75 + row * 0.09 : -1; // the first row is there from the start
    const y = box.y + (row + 0.5) * tall;
    ctx.globalAlpha *= ease(part(q, from, from + 0.2));
    label(ctx, one.year, box.x, y, size);
    for (let k = 0; k < one.athletes; k += 1) {
      ctx.fillStyle = k < games[0].athletes ? BLUE : RED;
      const grow = ease(part(q, from + k * 0.004, from + 0.15 + k * 0.004));
      ctx.fillRect(start + k * wide, y - tall * 0.3 * grow, wide * 0.78, tall * 0.6 * grow);
    }
    ctx.globalAlpha = ctx.shown;
  });
}

// two fields of squares of the same size: the larger discipline and ours
function sideBySide(ctx, quotas, box, show) {
  const columns = 16;
  const gap = Math.min(box.h * 0.13, 46);
  const lines = quotas.map((one) => Math.ceil(one.athletes / columns));
  const step = Math.min(box.w / columns, (box.h - gap * quotas.length) / lines.reduce((sum, one) => sum + one, 0));
  const left = box.x + (box.w - step * columns) / 2;
  let y = box.y;
  quotas.forEach((one, field) => {
    label(ctx, `${one.name} ${one.athletes}`, left, y + gap * 0.5, gap * 0.72);
    y += gap;
    for (let k = 0; k < one.athletes; k += 1) {
      const grow = ease(part(show, (k / one.athletes) * 0.6, (k / one.athletes) * 0.6 + 0.3));
      ctx.fillStyle = field ? RED : '#9db2ea';
      ctx.fillRect(left + (k % columns) * step, y + Math.floor(k / columns) * step, step * 0.82 * grow, step * 0.82 * grow);
    }
    y += lines[field] * step;
  });
}

function finalistsAtHome(ctx, { finalists, absent }, box, leave, time) {
  const columns = 4;
  const lines = Math.ceil(finalists / columns);
  const step = Math.min(box.w / columns, box.h / lines);
  const left = box.x + (box.w - step * columns) / 2;
  const away = Array.from({ length: absent }, (_, k) => (k * 6 + 5) % finalists);
  for (let k = 0; k < finalists; k += 1) {
    const gone = away.includes(k) ? leave : 0;
    const [x, y] = [left + ((k % columns) + 0.5) * step, box.y + (Math.floor(k / columns) + 0.5) * step];
    const side = step * mix(0.92, 0.8, gone);
    ctx.fillStyle = colourAt(['#ffd27a', QUIET], gone);
    ctx.fillRect(x - side / 2, y - side / 2, side, side);
    ctx.globalAlpha = ctx.shown * mix(1, 0.22, gone);
    const { turn, pose } = salto(still || gone > 0.5 ? 0 : (time / 1.8 + k * 0.13) % 1, 2, k % 2 ? 'tuck' : 'pike');
    eras.athlete(ctx, x, y, side * 0.7, turn, pose, { top: RED });
    ctx.globalAlpha = ctx.shown;
  }
}

function growing(ctx, box, show, time) {
  const steps = 6;
  const wide = box.w / steps;
  for (let k = 0; k < steps; k += 1) {
    const tall = box.h * mix(0.14, 0.66, k / (steps - 1)) * ease(part(show, k * 0.08, k * 0.08 + 0.5));
    ctx.fillStyle = k < steps - 1 ? QUIET : RED;
    ctx.fillRect(box.x + k * wide, box.y + box.h - tall, wide * 0.88, tall);
    if (k < steps - 1) continue;
    const { turn, pose } = salto(still ? 0.42 : (time / 1.8) % 1, 2, 'pike');
    const size = Math.min(box.h * 0.24, box.w * 0.3);
    eras.athlete(ctx, box.x + (k + 0.44) * wide, box.y + box.h - tall - box.h * 0.17, size, turn, pose, { top: RED });
  }
}

export function placesScene(numbers) {
  return (ctx, W, H, q, time) => {
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const box = area(W, H);
    const pictures = [
      [0, 2, () => rows(ctx, numbers.games, box, q)], [2, 3, () => sideBySide(ctx, numbers.quotas, box, part(q, 1.95, 2.4))],
      [3, 4, () => finalistsAtHome(ctx, numbers, box, ease(part(q, 3.35, 3.6)), time)],
      [4, 6, () => growing(ctx, box, part(q, 3.95, 4.5), time)],
    ];
    for (const [from, to, draw] of pictures) { // one drawing leaves before the next one comes
      ctx.shown = Math.min(from ? part(q, from - 0.05, from + 0.1) : 1, 1 - part(q, to - 0.15, to - 0.05));
      ctx.globalAlpha = ctx.shown;
      if (ctx.shown > 0) draw();
    }
    ctx.globalAlpha = 1;
  };
}
