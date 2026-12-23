// The eight disciplines side by side, until trampoline takes the whole screen.
import { INK, ease, mix, part, still } from '../anim/pen.js';
import { jumper, sign } from './signs.js';
import { TAB_BAR, narrow } from './tools.js';

const FAMILY = [
  ['Men’s artistic', 'horse', '#ffd38a'], ['Women’s artistic', 'beam', '#ff9db3'], ['Rhythmic', 'ribbon', '#d9c8ff'],
  ['Trampoline', null, '#1f4fd8'], ['Acrobatic', 'pyramid', '#ffe9a8'], ['Aerobic', 'ball', '#b9ecd9'],
  ['Parkour', 'wall', '#cfd5e6'], ['Gymnastics for All', 'hoop', '#ffc1cf'],
];
const OURS = 3;
export function stripsScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  ctx.fillStyle = '#fffaf4';
  ctx.fillRect(0, 0, W, H);
  const top = Math.max(H * 0.44, 312); // below the words
  const area = phone ? { x: 0, y: top, w: W, h: H - top - TAB_BAR } : { x: W * 0.5, y: 0, w: W * 0.5, h: H };
  const squeeze = ease(part(q, 1, 1.6)) * (1 - ease(part(q, 1.85, 2.05)));
  const open = ease(part(q, 1.95, 2.5));
  const ours = mix(mix(1, 0.62, squeeze), 60, open);
  const total = FAMILY.length - 1 + ours;
  let at = 0;
  FAMILY.forEach(([name, mark, colour], k) => {
    const share = (k === OURS ? ours : 1) / total;
    const full = phone ? area.h : area.w;
    const from = at * full;
    const long = share * full;
    at += share;
    const box = phone ? { x: 0, y: area.y + from, w: W, h: long } : { x: area.x + from, y: 0, w: long, h: H };
    if (k === OURS && open > 0) {
      box.x = mix(box.x, 0, open);
      box.y = mix(box.y, 0, open);
      box.w = mix(box.w, W, open);
      box.h = mix(box.h, H, open);
    }
    if (k !== OURS) strip(ctx, box, name, mark, colour, phone);
    else FAMILY.box = box;
  });
  const box = FAMILY.box;
  strip(ctx, box, open > 0.1 ? '' : 'Trampoline', null, '#1f4fd8', phone, '#fffaf4');
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.w + 1, box.h + 1);
  ctx.clip();
  const small = phone ? Math.min(box.h * 0.4, 44) : Math.min(box.w * 0.44, 90);
  const size = mix(small, phone ? W * 0.44 : Math.min(H * 0.38, W * 0.24), open);
  const x = phone ? mix(W * 0.86, W / 2, open) : mix(box.x + box.w / 2, W * 0.73, open);
  const y = phone ? mix(box.y + box.h * 0.96, H * 0.93, open) : mix(H * 0.9, H * 0.88, open);
  jumper(ctx, x, y, size, still ? 0.7 : time, 1.8);
  ctx.restore();
}
function strip(ctx, box, name, mark, colour, phone, ink = INK) {
  ctx.fillStyle = colour;
  ctx.fillRect(box.x, box.y, box.w + 1, box.h + 1);
  const size = Math.min(phone ? box.h : box.w * 0.8, 58);
  if (size < 12) return;
  if (mark) sign(ctx, mark, phone ? box.x + box.w * 0.86 : box.x + box.w / 2, phone ? box.y + box.h / 2 : box.h * 0.86, size * 0.4, ink);
  ctx.fillStyle = ink;
  ctx.textBaseline = 'middle';
  ctx.font = `italic 900 ${Math.round(Math.min(size * (phone ? 0.72 : 0.9), 54))}px 'Barlow Condensed', sans-serif`;
  ctx.save();
  ctx.translate(phone ? 22 : box.x + box.w / 2, phone ? box.y + box.h / 2 : box.h * 0.72);
  if (!phone) ctx.rotate(-Math.PI / 2);
  ctx.fillText(name.toUpperCase(), 0, 0, phone ? box.w * 0.7 : box.h * 0.68);
  ctx.restore();
}
