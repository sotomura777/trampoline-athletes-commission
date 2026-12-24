// One straight jump after another, in real time and to scale, beside a giraffe and a bus. The buttons change whose jump it is.
import { INK, RED, Stage, eras, still } from '../../anim/pen.js';
import { BED_LOOK, TALL, look, stand } from './look.js';
import { bus, giraffe, words } from './scenery.js';

const DEEP = 0.9; // metres the bed goes down in the drawing
const TOP = 10; // metres on the ruler

function ruler(ctx, right, floor, unit) {
  ctx.fillStyle = INK;
  for (let metre = 0; metre <= TOP; metre++) {
    ctx.fillRect(right + unit * 0.12, floor - metre * unit - 1, unit * (metre % 5 ? 0.18 : 0.32), 2);
    if (metre % 2) continue;
    words(ctx, metre === TOP ? `${TOP} m` : String(metre), right + unit * 0.12 + Math.max(unit * 0.4, 16), floor - metre * unit + 5, 16);
  }
}

function whatPeopleSay(ctx, right, floor, unit, phone) {
  ctx.save();
  ctx.globalAlpha = 0.55;
  ctx.fillStyle = '#fff';
  ctx.fillRect(right - 5.2 * unit, floor - 10 * unit, 5.2 * unit, 2 * unit);
  ctx.restore();
  words(ctx, 'What people say: 8 to 10 m', right - 8, floor - 9.55 * unit, phone ? 15 : 18, { align: 'right' });
}

// the red line where the feet get to, with the number
function feetLine(ctx, jump, { left, right, floor, unit, phone }) {
  ctx.save();
  ctx.strokeStyle = RED;
  ctx.lineWidth = 3;
  ctx.setLineDash([9, 7]);
  ctx.beginPath();
  ctx.moveTo(left, floor - jump.feet * unit);
  ctx.lineTo(right, floor - jump.feet * unit);
  ctx.stroke();
  ctx.restore();
  const label = left + (phone ? 2 : 10);
  const bottom = floor - Math.max(jump.feet, phone ? 5.9 : 0) * unit - 10;
  const [width, height] = phone ? [134, 34] : [224, 70];
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.roundRect(label, bottom - height, width, height, 10);
  ctx.fill();
  words(ctx, `Feet at ${jump.feet.toFixed(1)} m`, label + 10, bottom - 9, phone ? 25 : 38, { big: true, color: RED });
  if (!phone) words(ctx, jump.beside, label + 11, bottom - 47, 18);
}

// metres above the bed and metres the bed is pushed down, at this moment of the jump
function moment(clock, jump, { gravity, contact }) {
  if (clock < jump.air) return { above: (gravity * clock * (jump.air - clock)) / 2, sunk: 0 };
  const sunk = Math.sin(((clock - jump.air) / contact) * Math.PI) * DEEP;
  return { above: -sunk, sunk };
}

export function startHeight(band, data) {
  const [title, text, buttons] = ['h2', '.bf-text', '.ft-chips'].map((name) => band.querySelector(name));
  let jump = data.heights[0];
  let clock = jump.air / 2;

  const stage = new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    const phone = view.width < 821;
    const floor = view.height - 34;
    const unit = Math.min(floor / (phone ? 10.7 : 11.6), view.width / (phone ? 9.1 : 19.5));
    const right = view.width - (phone ? 1.25 : Math.max(1.6, (view.width / unit - 23) / 2)) * unit;
    const middle = right - 2.75 * unit;
    clock = still ? jump.air / 2 : (clock + passed) % (jump.air + data.contact);
    const { above, sunk } = moment(clock, jump, data);
    ctx.fillStyle = '#8fc6f2';
    ctx.fillRect(0, floor - unit * 0.35, view.width, view.height);
    ruler(ctx, right, floor, unit);
    whatPeopleSay(ctx, right, floor, unit, phone);
    if (!phone) bus(ctx, middle - 7.3 * unit, floor, unit);
    giraffe(ctx, middle - (phone ? 4.15 : 4.35) * unit, floor, unit);
    feetLine(ctx, jump, { left: phone ? 10 : middle - 8.7 * unit, right, floor, unit, phone });
    const bed = { ...BED_LOOK, depth: 0.1, leg: 0.2, dip: sunk * 1.9 };
    eras.bed(ctx, middle, floor - (data.bed - 0.23) * unit, 4.6 * unit, bed);
    stand(ctx, middle, floor - (data.bed + above) * unit, TALL * unit, eras.POSES.up, look(jump.woman));
  });

  buttons.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    jump = data.heights[Number(button.dataset.value)];
    [...buttons.children].forEach((one) => one.setAttribute('aria-pressed', one === button));
    title.textContent = jump.title;
    text.textContent = jump.text;
    clock = 0;
    stage.paint(0);
    stage.wake();
  });
  return stage;
}
