// The theme "for life" (/vision/for-life): the athletes who came back, the hours of a week and the pleasure of jumping.
// The numbers are written in the page when the site is built.
import { still } from '../anim/pen.js';
import { comebackScene } from './comeback.js';
import { sunAndRays } from './light.js';
import { jumper } from './signs.js';
import { startScenes } from './stage.js';
import { TAB_BAR, narrow } from './tools.js';
import { weekScene } from './week.js';

const dataOf = (name) => document.querySelector(`[data-scene="${name}"]`).dataset;
const { athletes, back, worlds } = dataOf('comeback');

function joyScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const x = phone ? W / 2 : W * 0.73;
  ctx.fillStyle = '#ffb38a';
  ctx.fillRect(0, 0, W, H);
  sunAndRays(ctx, W, H, x, H * (phone ? 0.72 : 0.52), 1, time);
  const size = phone ? Math.min(W * 0.34, H * 0.18) : Math.min(H * 0.34, W * 0.2);
  jumper(ctx, x, phone ? H - TAB_BAR - 10 : H * 0.88, size, still ? 0.7 : time, 1.8);
}

startScenes({
  comeback: { draw: comebackScene({ athletes: Number(athletes), back: Number(back), worlds: Number(worlds) }) },
  week: { draw: weekScene(Number(dataOf('week').hours)) },
  joy: { draw: joyScene },
});
