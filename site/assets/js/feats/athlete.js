// The athlete of the eras page doing one jump on the spot: a trampoline is vertical.
import { arc, ease, eras } from '../anim/pen.js';

const CONTACT = 0.09; // part of the jump in which the feet still touch the bed

// how far the bed is pushed down, 0 to 1
export const contactAt = (t) => Math.max(0, 1 - Math.min(t, 1 - t) / CONTACT);

export function drawJump(ctx, { x, floor, size, top, t, shape, look }) {
  const { POSES, athlete, blend } = eras;
  const closed = t < 0.3 ? ease((t - 0.08) / 0.2) : 1 - ease((t - 0.7) / 0.2);
  const turns = shape === 'tuck' ? 2 : 1;
  const rise = Math.max(0, floor - size * top);
  const y = floor - size * 0.47 - rise * arc(t);
  athlete(ctx, x, y, size, 360 * turns * ease((t - 0.08) / 0.84), blend(POSES.up, POSES[shape], closed), look);
}
