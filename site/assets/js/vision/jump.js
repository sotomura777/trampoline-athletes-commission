// The front page: one jump. The bed sinks with every problem and gives everything back on the way up.
import { RED, clamp, ease, eras, mix, part } from '../anim/pen.js';
import { sunAndRays } from './light.js';
import { BED, LOOK, NIGHT, colourAt, narrow, print, salto, standOn } from './tools.js';

const { athlete, bed } = eras;
const DOWN = 5; // problems
const SKY = [
  '#1b49d8', '#1a3cc0', '#142a96', '#101f74', '#0c1552', '#0a0f3c', '#1d44cf', '#2a5bf0', '#4482f8', '#62a4ff',
  '#7ab5ff', '#8cc3ff', '#9bceff', '#a9d8ff', '#ffd9a8', '#ffb38a',
];
const TRICKS = [
  ['tuck', 1], ['pike', 1], ['straight', 1], ['tuck', 2], ['pike', 2], ['straight', 1], ['tuck', 3], ['pike', 2], ['straight', 1],
  ['up', 0],
];

// flat clouds that fall behind as the athlete climbs
const CLOUDS = [
  [0.62, 7.6, 1], [0.93, 8.2, 0.8], [0.64, 9, 1.2], [0.98, 9.6, 1], [0.6, 10.3, 0.9], [0.94, 10.9, 1.1], [0.64, 11.6, 1.2],
  [0.95, 12.2, 1], [0.6, 13, 1], [0.95, 13.6, 0.9], [0.63, 14.2, 0.8],
  [0.9, 14.8, 1.3],
];
function clouds(ctx, W, H, q) {
  ctx.fillStyle = '#fffaf4';
  for (const [u, level, scale] of CLOUDS) {
    const y = H * 0.5 + (q - level) * H * 0.75;
    if (y < -200 || y > H + 200) continue;
    ctx.globalAlpha = narrow(W) ? part(y, H * 0.36, H * 0.46) : 1; // on a phone the words are at the top
    const x = (narrow(W) ? (u - 0.45) * 1.8 : u) * W;
    const r = Math.min(W, H) * 0.075 * scale;
    ctx.beginPath();
    for (const [dx, dy, k] of [[-1.5, 0.2, 0.7], [-0.5, -0.25, 1], [0.7, -0.05, 0.85], [1.6, 0.3, 0.6]]) {
      ctx.moveTo(x + dx * r + r * k, y + dy * r);
      ctx.arc(x + dx * r, y + dy * r, r * k, 0, 7);
    }
    ctx.rect(x - r * 1.5, y, r * 3.1, r * 0.89);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

export function jumpScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const x = phone ? W / 2 : W * 0.73;
  const size = phone ? Math.min(H * 0.27, W * 0.5) : Math.min(H * 0.38, W * 0.27);
  ctx.fillStyle = colourAt(SKY, q - 0.5);
  ctx.fillRect(0, 0, W, H);
  sunAndRays(ctx, W, H, x, H * (phone ? 0.68 : 0.5), part(q, 13.6, 14.8), time);
  clouds(ctx, W, H, q);

  const launch = DOWN + 1; // the moment the bed gives everything back
  const sink = q < launch ? ease(part(q, 0.6, 1)) * 0.3 + part(q, 1, DOWN + 0.7) * 0.95 : 0;
  const recoil = part(q, DOWN + 0.72, launch);
  const dip = q < launch ? sink * (1 - ease(recoil)) : Math.sin((q - launch) * 26) * 0.35 * Math.exp(-(q - launch) * 7);
  const climb = Math.max(0, q - launch);
  const width = phone ? W * 1.02 : W * 0.5;
  const front = H * (phone ? 0.9 : 0.86) + climb * H * 0.95;
  if (front < H * 1.7) {
    const spot = bed(ctx, x, front, width, { ...BED, dip })(0, 0.5);
    if (q < launch) {
      if (q >= 1) weight(ctx, x, spot[1], size, Math.min(DOWN, Math.floor(q)), 1 - recoil);
      standOn(ctx, x, spot[1], size, part(sink, 0, 1.25) * (1 - recoil));
      return;
    }
  }
  flying(ctx, W, H, x, size, climb, phone);
}

// what pushes down: lines that press on the athlete, one more for each problem
function weight(ctx, x, y, size, count, strength) {
  ctx.save();
  ctx.globalAlpha = 0.9 * clamp(strength);
  ctx.strokeStyle = RED;
  ctx.lineWidth = Math.max(4, size * 0.03);
  for (let k = 0; k < count; k += 1) {
    const top = y - size * (1.42 + k * 0.15);
    const half = size * (0.17 + k * 0.1);
    ctx.beginPath();
    ctx.moveTo(x - half, top);
    ctx.lineTo(x, top + size * 0.09);
    ctx.lineTo(x + half, top);
    ctx.stroke();
  }
  ctx.restore();
}

function flying(ctx, W, H, x, size, climb, phone) {
  const count = TRICKS.length;
  const index = Math.min(count - 1, Math.floor(climb));
  const t = Math.min(1, climb - index);
  const middle = H * (phone ? 0.7 : 0.5);
  const y = mix(H * 0.6, middle, ease(part(climb, 0, 0.35)));
  if (index === count - 1) {
    const grow = ease(part(t, 0, 0.35));
    const [centre, height] = phone ? [y - H * 0.06, H * 0.52] : [y + H * 0.04, H * 0.8];
    print(ctx, 'flight', x, centre + (1 - grow) * H * 0.5, height, RED, mix(-24, 6, grow));
    return;
  }
  const [trick, turns] = TRICKS[index];
  for (let k = 5; k > 0; k -= 1) {
    const before = salto(clamp(t - k * 0.035), turns, trick);
    ctx.globalAlpha = 0.05 + (5 - k) * 0.025;
    athlete(ctx, x, y + k * size * 0.07, size, before.turn, before.pose, LOOK, NIGHT);
  }
  ctx.globalAlpha = 1;
  const now = salto(t, turns, trick);
  athlete(ctx, x, y, size, now.turn, now.pose, LOOK);
}
export const lightWords = (q) => q < 9;
