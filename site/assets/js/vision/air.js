// One jump in real time: the height follows from the seconds in the air.
import { INK, eras, still } from '../anim/pen.js';
import { BED, LOOK, TAB_BAR, feetBelow, narrow, salto, standOn } from './tools.js';

const { athlete, bed, POSES } = eras;
const GRAVITY = 9.81;
const AIR = 1.8;
const REST = 0.42;
const air = { start: 0, count: 0 };
const AIR_TRICKS = [['tuck', 2], ['pike', 1], ['straight', 1], ['tuck', 3]];
export function airScene(ctx, W, H, q, time) {
  const phone = narrow(W);
  const x = phone ? W / 2 : W * 0.73;
  ctx.fillStyle = '#bfe3ff';
  ctx.fillRect(0, 0, W, H);
  const cycle = AIR + REST;
  const whole = (time - air.start) / cycle;
  const now = still ? AIR / 2 : (whole % 1) * cycle;
  const [trick, turns] = AIR_TRICKS[(Math.floor(whole) + air.count) % AIR_TRICKS.length];
  const flying = now < AIR;
  const seconds = Math.min(now, AIR);
  const floor = phone ? H - TAB_BAR - 18 : H * 0.9;
  const top = phone ? 352 : 96; // nothing goes over the button on a phone or under the menu on a computer
  const highest = (GRAVITY * AIR ** 2) / 8; // metres
  const tall = phone ? 2.55 : 1.95; // metres of the figure: larger than life, or a phone would show an ant
  const metre = (floor - top) / (highest + tall);
  const size = tall * metre;
  const height = seconds * (AIR - seconds) * (GRAVITY / 2) * metre;
  const radius = phone ? Math.min(W * 0.29, (floor - top) * 0.4) : Math.min(W * 0.4, H * 0.36);
  clock(ctx, x, phone ? top + radius : H * 0.49, radius, seconds, flying);
  const press = flying ? 0 : Math.sin((Math.PI * (now - AIR)) / REST);
  const spotNow = bed(ctx, x, floor, phone ? W * 0.94 : W * 0.4, { ...BED, dip: press * 1.5 })(0, 0.5);
  if (!flying) {
    standOn(ctx, x, spotNow[1], size, press);
    return;
  }
  const { turn, pose } = salto(seconds / AIR, turns, trick);
  athlete(ctx, x, spotNow[1] - feetBelow(POSES.up, size) - height, size, turn, pose, LOOK);
}
function clock(ctx, x, y, r, seconds, flying) {
  ctx.fillStyle = '#fffaf4';
  ctx.beginPath();
  ctx.arc(x, y, r, 0, 7);
  ctx.fill();
  ctx.fillStyle = flying ? '#ffc1cf' : '#ff9db3';
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + (seconds / 2) * Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = INK;
  ctx.lineWidth = r * 0.07;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, 7);
  ctx.stroke();
  ctx.fillStyle = INK;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `italic 900 ${Math.round(r * 0.42)}px 'Barlow Condensed', sans-serif`;
  ctx.fillText(seconds.toFixed(2), x - r * 0.52, y - r * 0.24);
  ctx.textAlign = 'start';
}


export function jumpAgain() {
  air.start = performance.now() / 1000;
  air.count += 1;
}
