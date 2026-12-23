// The four marks of a routine: the stopwatch, the landing and the table light up first, the eye of the judge comes last.
import { INK, PAPER, RED, ease, part, still } from '../anim/pen.js';
import { TAB_BAR, colourAt, narrow } from './tools.js';

const NAMES = ['Height', 'Centre', 'Difficulty', 'Execution'];
const LIT = ['#bfe3ff', '#ffd98f', '#b9ecd9', '#ffc1cf'];

function clock(ctx, r, time) {
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, 7);
  ctx.stroke();
  ctx.fillRect(-r * 0.12, -r * 1.36, r * 0.24, r * 0.3);
  const angle = still ? 0.8 : (time / 1.8) * Math.PI * 2; // one turn for each jump
  ctx.strokeStyle = RED;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(Math.sin(angle) * r * 0.72, -Math.cos(angle) * r * 0.72);
  ctx.stroke();
}

function landing(ctx, r, time) {
  ctx.strokeRect(-r * 1.2, -r * 0.85, r * 2.4, r * 1.7);
  ctx.strokeStyle = RED;
  ctx.strokeRect(-r * 0.5, -r * 0.42, r, r * 0.84);
  const beat = still ? 0.5 : (time / 1.8) % 1;
  ctx.fillStyle = RED;
  ctx.beginPath();
  ctx.arc(0, 0, r * 0.16, 0, 7);
  ctx.fill();
  ctx.globalAlpha *= 1 - beat;
  ctx.beginPath();
  ctx.arc(0, 0, r * (0.16 + beat * 0.7), 0, 7);
  ctx.stroke();
}

function table(ctx, r, time) {
  const active = still ? 1 : Math.floor(time / 0.9) % 4;
  for (let k = 0; k < 4; k += 1) {
    const y = r * (-0.95 + k * 0.52);
    ctx.fillStyle = k === active ? RED : INK;
    ctx.fillRect(-r * 1.1, y, r * 1.3, r * 0.26);
    ctx.fillRect(r * 0.5, y, r * 0.6, r * 0.26);
  }
}

function eye(ctx, r, time) {
  const open = still ? 1 : Math.min(1, Math.abs(Math.sin(time * 0.9)) * 6);
  ctx.beginPath();
  ctx.moveTo(-r * 1.25, 0);
  ctx.quadraticCurveTo(0, -r * 1.3 * open, r * 1.25, 0);
  ctx.quadraticCurveTo(0, r * 1.3 * open, -r * 1.25, 0);
  ctx.stroke();
  ctx.fillStyle = RED;
  ctx.beginPath();
  ctx.ellipse(0, 0, r * 0.34, r * 0.34 * open, 0, 0, 7);
  ctx.fill();
}
const DRAWN = [clock, landing, table, eye];

export function marksScene(ctx, W, H, q, time) {
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const top = phone ? Math.max(H * 0.42, 300) : 100;
  const box = phone ? { x: 18, y: top, w: W - 36, h: H - top - TAB_BAR - 12 } : { x: W * 0.52, y: top, w: W * 0.43, h: H - top - 30 };
  const [wide, tall] = [box.w / 2, box.h / 2];
  DRAWN.forEach((draw, k) => {
    const on = ease(k < 3 ? part(q, 0.1 + k * 0.18, 0.3 + k * 0.18) : part(q, 0.95, 1.2));
    const [x, y] = [box.x + (k % 2) * wide + 5, box.y + Math.floor(k / 2) * tall + 5];
    ctx.fillStyle = colourAt(['#edf0f6', LIT[k]], on);
    ctx.fillRect(x, y, wide - 10, tall - 10);
    const r = Math.min(wide * 0.26, tall * 0.22);
    ctx.save();
    ctx.globalAlpha = 0.25 + on * 0.75;
    ctx.translate(x + wide / 2 - 5, y + tall * 0.42);
    Object.assign(ctx, { strokeStyle: INK, fillStyle: INK, lineWidth: r * 0.14, lineCap: 'round', lineJoin: 'round' });
    draw(ctx, r, on > 0.5 ? time : 0);
    ctx.restore();
    ctx.globalAlpha = 0.35 + on * 0.65;
    ctx.fillStyle = INK;
    ctx.font = `italic 900 ${Math.round(Math.min(tall * 0.15, wide * 0.17))}px 'Barlow Condensed', sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText(NAMES[k], x + wide / 2 - 5, y + tall * 0.87);
    ctx.textAlign = 'start';
    ctx.globalAlpha = 1;
  });
}
