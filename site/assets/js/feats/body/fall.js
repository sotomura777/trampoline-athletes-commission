// The speed of the return to the bed: the fall, slowed down, past the sign of a 30 zone and a radar.
import { Stage, clamp, eras, still } from '../../anim/pen.js';
import { BED_LOOK, TALL, look, stand } from './look.js';
import { radar, roadSign } from './scenery.js';

const SLOWER = 0.45;
const REST = 0.7; // seconds on the bed before the next fall
const STREAKS = [[-0.42, 0.9], [0, 1.3], [0.42, 0.8]]; // [beside the body, how long], in metres

export function startFall(band, { heights, gravity, bed, speed_limit: limit }) {
  const [{ air, speed, rise }] = heights;
  const fall = air / 2;
  let clock = 0;
  return new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    clock = (clock + passed * SLOWER) % (fall + REST);
    const t = still ? fall : Math.min(clock, fall);
    const landed = t >= fall;
    const unit = Math.min(view.height / 7.3, view.width / 8);
    const floor = view.height - unit * 0.2;
    const middle = view.width / 2 + unit * 1.2;
    const sunk = landed && !still ? Math.sin(clamp((clock - fall) / REST) * Math.PI) * 0.7 : 0;
    const feet = floor - (bed + rise - (gravity * t * t) / 2 - sunk) * unit;
    roadSign(ctx, middle - unit * 4.1, floor, unit, limit);
    radar(ctx, middle - unit * 3.4, floor - unit * 6.5, unit, landed ? speed : gravity * t * 3.6, limit);
    eras.bed(ctx, middle, floor - unit * (bed - 0.3), unit * 4.2, { ...BED_LOOK, depth: 0.13, leg: 0.21, dip: sunk * 2 });
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 4;
    for (const [side, length] of STREAKS) {
      ctx.beginPath();
      ctx.moveTo(middle + side * unit, feet - unit * 2.2);
      ctx.lineTo(middle + side * unit, feet - unit * 2.2 - (t / fall) * length * unit);
      ctx.stroke();
    }
    stand(ctx, middle, feet, TALL * unit * 1.1, eras.POSES.up, look(false));
  });
}
