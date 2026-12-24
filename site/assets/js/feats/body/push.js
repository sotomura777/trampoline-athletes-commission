// Thirteen people in a pyramid, pressing one bed down.
import { RED, Stage, eras, still } from '../../anim/pen.js';
import { BED_LOOK, BLUE, stand } from './look.js';

const ROWS = [6, 4, 2, 1]; // people, from the bed up
const TOPS = [RED, BLUE, '#fff'];

export function startPush(band) {
  let clock = 0;
  return new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    clock += passed;
    const width = Math.min(view.width * 0.84, view.height * 1.05);
    const size = Math.min(width * 0.25, view.height * 0.21);
    const front = view.height - width * 0.17;
    const press = 1.15 + (still ? 0 : Math.sin(clock * 3) * 0.06);
    const ground = front - width * 0.1 + press * width * 0.05;
    eras.bed(ctx, view.width / 2, front, width, { ...BED_LOOK, depth: 0.2, leg: 0.15, dip: press });
    for (let row = ROWS.length - 1; row >= 0; row--) {
      for (let i = 0; i < ROWS[row]; i++) {
        const x = view.width / 2 + (i - (ROWS[row] - 1) / 2) * size * 0.4;
        const woman = (i + row) % 2 === 1;
        const pose = row === ROWS.length - 1 ? eras.POSES.up : { ...eras.POSES.straight, arm: 14 };
        stand(ctx, x, ground - row * size * 0.79, size, pose, { woman, hair: woman ? 'bun' : '', top: TOPS[(i + row * 2) % 3] });
      }
    }
  });
}
