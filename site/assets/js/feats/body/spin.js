// A record and a gymnast, both turning at their real speed.
import { INK, PAPER, RED, Stage, eras, still } from '../../anim/pen.js';
import { look } from './look.js';
import { record, words } from './scenery.js';

export function startSpin(band, { spin }) {
  let clock = 0;
  return new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    clock += still ? 0 : passed;
    const radius = Math.min(view.width * 0.235, view.height * 0.36);
    const [disc, body, y] = [view.width * 0.26, view.width * 0.75, view.height * 0.45];
    const size = radius * (view.width < 480 ? 2.5 : 2.3);
    record(ctx, disc, y, radius, ((clock * spin.vinyl) / 60) * Math.PI * 2);
    ctx.beginPath();
    ctx.arc(body, y, radius, 0, 7);
    ctx.fillStyle = PAPER;
    ctx.fill();
    eras.athlete(ctx, body, y, size, (((clock * spin.gymnast) / 60) * 360 + 30) % 360, eras.POSES.tuck, look(false));
    const letter = Math.min(72, radius * 0.62);
    const under = y + radius + letter * 1.05;
    for (const [x, turns, color] of [[disc, spin.vinyl, INK], [body, spin.gymnast, RED]]) {
      words(ctx, String(Math.round(turns)), x, under, letter, { align: 'center', big: true, color });
      words(ctx, 'turns a minute', x, under + 24, 18, { align: 'center' });
    }
  });
}
