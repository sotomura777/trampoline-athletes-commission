// Ages on a line, from the youngest at the Worlds to the veteran as old as the trampoline.
import { INK, RED, Stage, eras, mix, still } from '../../anim/pen.js';
import { BLUE, PAD, look, stand } from './look.js';
import { words } from './scenery.js';
import { safe } from '../words.js';

const [FIRST, LAST] = [10, 88]; // years at the two ends of the line
const LONG = 17; // letters: a longer name goes in two lines

export const ageList = (ages) => `<ul class="bf-ages">${ages.map(({ age, name }) => `<li><b>${age}</b>${safe(name)}</li>`).join('')}</ul>`;

function label(ctx, name, x, y, align) {
  const lines = name.split(', ').flatMap((part) => (part.length > LONG ? part.split(/ (?=\S+$)/) : [part]));
  lines.forEach((text, i) => words(ctx, text, x, y + i * 19, 17, { align }));
}

function drawLine(ctx, view, at, line) {
  ctx.fillStyle = PAD;
  ctx.fillRect(0, line, view.width, 10);
  ctx.fillStyle = INK;
  for (let age = 20; age <= 80; age += 10) ctx.fillRect(at(age) - 1, line + 10, 2, 8);
}

export function startAges(band, { ages }) {
  let clock = 0;
  return new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    clock += passed;
    const phone = view.width < 700;
    const edge = phone ? 16 : 10;
    const at = (age) => mix(edge, view.width - edge, (age - FIRST) / (LAST - FIRST));
    const line = view.height * 0.66;
    const size = phone ? 78 : 132;
    drawLine(ctx, view, at, line);
    ages.forEach(({ id, age, name }, i) => {
      const old = id === 'veteran';
      const hop = still ? 0 : Math.max(0, Math.sin(clock * 2.6 - i * 0.7)) * size * 0.34;
      const tall = size * (old ? 1.25 : 0.8);
      const pose = hop > 4 ? eras.POSES.up : { ...eras.POSES.straight, arm: 12 };
      stand(ctx, at(age), line - hop - tall * 0.09, tall, pose, { ...look(i % 2 === 0 && !old), top: old ? '#fff' : [BLUE, RED][i % 2] });
      const drop = phone && i % 2 ? 34 : 0; // two rows of numbers, so that neighbours do not touch
      const number = { align: 'center', big: true, color: old ? RED : INK };
      words(ctx, String(age), at(age), line + (phone ? 46 : 62) + drop, phone ? 32 : 50, number);
      const beside = id === 'oldest'; // too near the one before to have its name in the middle
      if (!phone) label(ctx, name, at(age) - (beside ? 22 : 0), line + 86, beside ? 'left' : 'center');
    });
  });
}
