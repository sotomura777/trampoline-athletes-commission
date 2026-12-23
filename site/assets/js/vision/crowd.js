// One hundred people around a hero. Without the hero they leave; a good story brings some of them back, and then everybody.
import { RED, clamp, ease, eras, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { LOOK, NIGHT, TAB_BAR, narrow, salto } from './tools.js';

const PEOPLE = 100;
const HAPPY = ['#ffd27a', '#8fd6bd', '#ff9db3', '#9cc4ff'];
const orderOf = (k) => ((k * 37 + 11) % PEOPLE) / PEOPLE; // who moves first, without a visible pattern

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.53, y: 92, w: W * 0.42, h: H - 120, columns: 20 };
  const top = Math.max(H * 0.42, 300);
  return { x: 16, y: top, w: W - 32, h: H - top - TAB_BAR - 14, columns: 20 };
}

function spotlight(ctx, x, y, radius, top, strength) {
  if (strength <= 0) return;
  ctx.fillStyle = '#ffe9c4';
  ctx.globalAlpha = 0.16 * strength;
  ctx.beginPath();
  ctx.moveTo(x - radius * 0.2, top);
  ctx.lineTo(x + radius * 0.2, top);
  ctx.lineTo(x + radius, y);
  ctx.lineTo(x - radius, y);
  ctx.fill();
  ctx.globalAlpha = 0.92 * strength;
  ctx.beginPath();
  ctx.ellipse(x, y, radius, radius * 0.2, 0, 0, 7);
  ctx.fill();
  ctx.globalAlpha = 1;
}

function person(ctx, x, y, size, colour) {
  ctx.fillStyle = colour;
  ctx.beginPath();
  ctx.arc(x, y, size * 0.27, 0, 7);
  ctx.fill();
  ctx.beginPath();
  ctx.roundRect(x - size * 0.36, y + size * 0.34, size * 0.72, size * 0.62, size * 0.2);
  ctx.fill();
}

export function crowdScene(fans) {
  return (ctx, W, H, q, time) => {
    ctx.fillStyle = NIGHT;
    ctx.fillRect(0, 0, W, H);
    const { x, y, w, h, columns } = area(W, H);
    const rows = PEOPLE / columns;
    const step = Math.min(w / columns, (h * 0.4) / rows);
    const left = x + (w - step * columns) / 2;
    const stands = y + h - rows * step;
    const back = ease(part(q, 2.95, 3.3));
    const hero = Math.max(1 - ease(part(q, 0.9, 1.15)), back);

    const floor = stands - step * 0.9;
    const size = Math.min((floor - y) * 0.56, w * 0.42);
    spotlight(ctx, x + w / 2, floor, size * 0.8, y - 90, mix(0.35, 1, hero));
    if (hero > 0) {
      const { turn, pose } = salto(still ? 0.42 : (time / 1.9) % 1, 2, 'pike');
      ctx.globalAlpha = hero;
      eras.athlete(ctx, x + w / 2, floor - size * 0.95 - (1 - hero) * size * 0.5, size, turn, pose, LOOK);
      ctx.globalAlpha = 1;
    }
    for (let k = 0; k < PEOPLE; k += 1) {
      const order = orderOf(k);
      const leaving = ease(part(q, 1.1 + order * 0.5, 1.3 + order * 0.5));
      const won = order < fans / PEOPLE;
      const story = won ? ease(part(q, 2 + order * 1.2, 2.15 + order * 1.2)) : 0;
      const here = Math.max(1 - leaving, story, ease(part(q, 3 + order * 0.4, 3.2 + order * 0.4)));
      const lift = still ? 0 : Math.max(0, Math.sin(time * 5 + k * 1.7)) * step * 0.18 * here * Math.max(hero, story);
      const [px, py] = [left + ((k % columns) + 0.5) * step, stands + Math.floor(k / columns) * step + step * 0.3];
      person(ctx, px, py, step, '#1c2560'); // the empty seat
      ctx.globalAlpha = clamp(here);
      const lights = q > 1.9 && back < 0.5 && won;
      person(ctx, px, py - lift + (1 - here) * step * 0.6, step, lights ? RED : HAPPY[(k * 7 + (k >> 2)) % HAPPY.length]);
      ctx.globalAlpha = 1;
    }
  };
}

export function storiesDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#9cc4ff';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const x = phone ? W * 0.5 : W * 0.74;
  const size = phone ? Math.min(W * 0.4, H * 0.22) : Math.min(H * 0.32, W * 0.2);
  spotlight(ctx, x, H * 0.86, size * 1.35, -40, 1);
  jumper(ctx, x, H * 0.86, size, still ? 0.7 : time, 1.8);
}
