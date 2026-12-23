// Many screens. Freestyle (another colour) is on almost all of them; then our sport, which did not change, takes its place there too.
import { ease, eras, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow, salto } from './tools.js';

const LIT = ['#bfe3ff', '#ffd98f', '#ffc1cf', '#b9ecd9'];
const OFF = '#1c2560';

export function shownScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  ctx.fillStyle = '#0a0f3c';
  ctx.fillRect(0, 0, W, H);
  const top = phone ? Math.max(H * 0.42, 300) : 92;
  const box = phone ? { x: 12, y: top, w: W - 24, h: H - top - TAB_BAR - 8 } : { x: W * 0.51, y: top, w: W * 0.46, h: H - top - 22 };
  const [across, rows] = [4, 3];
  const [wide, tall] = [box.w / across, box.h / rows];
  for (let k = 0; k < across * rows; k += 1) {
    const order = (k * 5 + 7) % (across * rows); // the first one that lights up is not in a corner
    const others = ease(part(q, 0.95 + order * 0.04, 1.15 + order * 0.04)) * (1 - ease(part(q, 1.9, 2.05)));
    const ours = order === 0 ? 1 : ease(part(q, 2 + order * 0.04, 2.15 + order * 0.04));
    const [x, y, w, h] = [box.x + (k % across) * wide + 4, box.y + Math.floor(k / across) * tall + 4, wide - 8, tall - 8];
    ctx.save();
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, 10);
    ctx.clip();
    ctx.fillStyle = OFF;
    ctx.fillRect(x, y, w, h);
    ctx.globalAlpha = Math.max(ours, others);
    ctx.fillStyle = ours > 0 ? LIT[k % LIT.length] : '#ff9db3';
    ctx.fillRect(x, y, w, h);
    if (ours > 0) jumper(ctx, x + w / 2, y + h * 0.87, Math.min(w * 0.42, h * 0.38), still ? 0.7 : time + k * 0.31, 1.8);
    else if (others > 0) {
      const { turn, pose } = salto(still ? 0.42 : (time / 1.3 + k * 0.17) % 1, 2, 'tuck');
      eras.athlete(ctx, x + w / 2, y + h / 2, Math.min(w, h) * 0.62, turn, pose, { top: '#1f4fd8' });
    }
    ctx.restore();
  }
}
