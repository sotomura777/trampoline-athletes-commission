// What holds the sport up: one thin leg that shakes, then four, and room on top for the people who jump.
import { INK, PAPER, RED, ease, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow, standOn } from './tools.js';

const LEGS = [
  { name: 'Public funds', colour: '#5b6684', at: 0.5, to: 0.12 }, { name: 'Parks', colour: '#e60046', at: 0.37, to: 0.37 },
  { name: 'Clubs', colour: '#1f4fd8', at: 0.63, to: 0.63 }, { name: 'Fans', colour: '#0f7a5a', at: 0.88, to: 0.88 },
];

function leg(ctx, x, floor, wide, tall, { name, colour }) {
  ctx.fillStyle = colour;
  ctx.fillRect(x - wide / 2, floor - tall, wide, tall);
  ctx.save();
  ctx.translate(x, floor - tall / 2);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = PAPER;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `italic 800 ${Math.round(Math.min(wide * 0.62, tall * 0.22))}px 'Barlow Condensed', sans-serif`;
  if (tall > wide * 1.6) ctx.fillText(name, 0, wide * 0.03);
  ctx.restore();
}

export function pillarsScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  ctx.fillStyle = '#b9ecd9';
  ctx.fillRect(0, 0, W, H);
  const top = phone ? Math.max(H * 0.42, 300) : 90;
  const [left, w] = phone ? [22, W - 44] : [W * 0.54, W * 0.4];
  const floor = phone ? H - TAB_BAR - 10 : H * 0.94;
  const tall = (floor - top) * 0.44;
  const wide = Math.min(w * 0.13, tall * 0.34);
  const strong = ease(part(q, 0.95, 1.4));
  const team = ease(part(q, 1.95, 2.3));
  const shake = still ? 0 : Math.sin(time * 2.3) * 0.045 * (1 - strong);

  ctx.fillStyle = '#8fd6bd';
  ctx.fillRect(phone ? 0 : W * 0.5, floor, W, H - floor);
  LEGS.forEach((one, k) => {
    const grow = k ? ease(part(q, 0.95 + k * 0.1, 1.2 + k * 0.1)) : 1;
    leg(ctx, left + w * mix(one.at, one.to, strong), floor, wide, tall * grow, one);
  });
  ctx.save();
  ctx.translate(left + w / 2, floor - tall);
  ctx.rotate(shake);
  const thick = Math.max(8, tall * 0.07);
  ctx.fillStyle = INK;
  ctx.fillRect(-w / 2, -thick, w, thick);
  const size = Math.min((floor - tall - top) * 0.42, w * 0.25);
  if (team < 1) {
    ctx.globalAlpha = 1 - team;
    jumper(ctx, 0, -thick - size * 0.12, size, still ? 0.7 : time, 1.8);
  }
  ctx.globalAlpha = team;
  const team3 = [RED, '#1f4fd8', '#ffb000'];
  if (team > 0) {
    team3.forEach((colour, k) => {
      const hop = still ? 0 : Math.max(0, Math.sin(time * 3 + k * 1.1)) * size * 0.12;
      standOn(ctx, (k - 1) * w * 0.28, -thick - hop + (1 - team) * size * 0.4, size * 1.55, 0.1, { top: colour });
    });
  }
  ctx.restore();
}
