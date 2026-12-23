// A competition on a screen, told in four moments: who jumps, the live stream, the interview and everything that comes after.
import { INK, PAPER, RED, ease, eras, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { TAB_BAR, narrow, salto, standOn } from './tools.js';

const BLUE = '#1f4fd8';
const POSTS = ['#bfe3ff', '#ffd98f', '#ffc1cf', '#b9ecd9', '#d9c8ff', '#ffb38a'];

function letters(ctx, text, x, y, size, colour) {
  ctx.fillStyle = colour;
  ctx.font = `italic 900 ${Math.round(size)}px 'Barlow Condensed', sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x, y);
  ctx.textAlign = 'start';
}

// two athletes, one on each side of a slanted line
function versus(ctx, { x, y, w, h }, time) {
  ctx.fillStyle = BLUE;
  ctx.fillRect(x, y, w, h);
  ctx.fillStyle = RED;
  ctx.beginPath();
  ctx.moveTo(x + w * 0.58, y);
  ctx.lineTo(x + w, y);
  ctx.lineTo(x + w, y + h);
  ctx.lineTo(x + w * 0.42, y + h);
  ctx.fill();
  const size = Math.min(h * 0.74, w * 0.5);
  const breath = still ? 0 : (Math.sin(time * 2) + 1) * 0.12;
  standOn(ctx, x + w * 0.23, y + h * 0.95, size, breath, { top: RED });
  standOn(ctx, x + w * 0.77, y + h * 0.95, size, 0.24 - breath, { top: BLUE });
  letters(ctx, 'VS', x + w / 2, y + h * 0.5, Math.min(h * 0.34, w * 0.2), PAPER);
}

function live(ctx, { x, y, w, h }, time) {
  ctx.fillStyle = '#bfe3ff';
  ctx.fillRect(x, y, w, h);
  jumper(ctx, x + w / 2, y + h * 0.86, Math.min(h * 0.36, w * 0.3), still ? 0.7 : time, 1.8);
  const tag = Math.min(h * 0.13, w * 0.09);
  ctx.fillStyle = RED;
  ctx.fillRect(x + tag * 0.5, y + tag * 0.5, tag * 2.3, tag);
  letters(ctx, 'LIVE', x + tag * 1.65, y + tag * 1.04, tag * 0.82, PAPER);
}

// the athlete, a microphone that comes in, and words that are still being said
function interview(ctx, { x, y, w, h }, time) {
  ctx.fillStyle = '#ffd98f';
  ctx.fillRect(x, y, w, h);
  const size = h * 1.35;
  const breath = still ? 0 : (Math.sin(time * 7) + 1) * 0.1; // still out of breath
  standOn(ctx, x + w * 0.36, y + h * 1.5, size, breath, { top: RED });
  ctx.strokeStyle = INK;
  ctx.lineCap = 'round';
  ctx.lineWidth = h * 0.035;
  ctx.beginPath();
  ctx.moveTo(x + w * 0.74, y + h * 1.02);
  ctx.lineTo(x + w * 0.51, y + h * 0.62);
  ctx.stroke();
  ctx.fillStyle = INK;
  ctx.beginPath();
  ctx.arc(x + w * 0.5, y + h * 0.6, h * 0.05, 0, 7);
  ctx.fill();
  const bars = 9;
  for (let k = 0; k < bars; k += 1) {
    const loud = still ? 0.5 : Math.abs(Math.sin(time * 6 + k * 1.9) * Math.sin(time * 1.7 + k));
    const tall = h * mix(0.05, 0.28, loud);
    ctx.fillStyle = RED;
    ctx.fillRect(x + w * (0.6 + k * 0.037), y + h * 0.3 - tall / 2, w * 0.02, tall);
  }
}

// the same routine, on more and more screens
function posts(ctx, { x, y, w, h }, time, spread) {
  ctx.fillStyle = INK;
  ctx.fillRect(x, y, w, h);
  const [columns, rows] = w > h * 1.2 ? [5, 3] : [4, 4];
  const [wide, tall] = [w / columns, h / rows];
  for (let k = 0; k < columns * rows; k += 1) {
    const order = ((k * 7 + 3) % (columns * rows)) / (columns * rows);
    const grow = ease(part(spread, order * 0.7, order * 0.7 + 0.25));
    if (grow <= 0) continue;
    const [cx, cy] = [x + ((k % columns) + 0.5) * wide, y + (Math.floor(k / columns) + 0.5) * tall];
    ctx.fillStyle = POSTS[k % POSTS.length];
    ctx.fillRect(cx - (wide / 2 - 3) * grow, cy - (tall / 2 - 3) * grow, (wide - 6) * grow, (tall - 6) * grow);
    const { turn, pose } = salto(still ? 0.42 : (time / 1.8 + k * 0.13) % 1, 3, 'tuck');
    eras.athlete(ctx, cx, cy, Math.min(wide, tall) * 0.62 * grow, turn, pose, { top: RED });
  }
}

const MOMENTS = [versus, live, interview, posts];

export function toldScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  ctx.fillStyle = '#ffc1cf';
  ctx.fillRect(0, 0, W, H);
  const top = phone ? Math.max(H * 0.42, 300) : 0;
  const w = phone ? W - 44 : W * 0.43;
  const h = Math.min(phone ? H - top - TAB_BAR - 24 : H * 0.62, w * (phone ? 0.95 : 0.72));
  const box = { x: phone ? 22 : W * 0.52, y: phone ? top + 6 : H * 0.53 - h / 2, w, h };
  const edge = w * 0.022;
  ctx.fillStyle = INK;
  ctx.beginPath();
  ctx.roundRect(box.x - edge, box.y - edge, w + edge * 2, h + edge * 2, edge * 1.6);
  ctx.fill();
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, w, h);
  ctx.clip();
  MOMENTS.forEach((moment, k) => { // each one slides over the one before
    const arrive = k ? ease(part(q, k - 0.12, k + 0.12)) : 1;
    const covered = part(q, k + 0.88, k + 1.13) === 1 && k < MOMENTS.length - 1;
    if (arrive <= 0 || covered) return;
    ctx.save();
    ctx.beginPath();
    const slid = { ...box, x: box.x + (1 - arrive) * w };
    ctx.rect(slid.x, slid.y, w, h);
    ctx.clip();
    moment(ctx, slid, time, part(q, 3, 3.7));
    ctx.restore();
  });
  ctx.restore();
}
