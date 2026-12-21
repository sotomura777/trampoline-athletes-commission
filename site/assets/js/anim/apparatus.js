// The three apparatus of the gymnast that follows the page: their measures and their drawing.
import { eras, RED } from './pen.js';
import { doubleMini, trampoline, tumbling } from './passes.js';

const FAR = 4000;
const BED = {
  frame: '#5b6684', pad: '#1f4fd8', under: '#cfdcf8', mesh: '#ffffff', spring: '#8d97b5', mark: RED, fine: 26, leg: 0.17, depth: 0.2,
};

// the trampoline stands still and the gymnast jumps on its cross
function trampolineLayout(width, height) {
  const bedWidth = Math.min(width / 1.2, height * 0.72);
  const front = height - bedWidth * BED.leg - 5;
  const floor = front - (bedWidth * BED.depth) / 2;
  const size = bedWidth * 0.34;
  return { x: width / 2, front, floor, size, bedWidth, give: bedWidth * 0.1, rise: floor - size * 1.02 };
}

function tumblingLayout(width, height) {
  const size = Math.min(height * 0.36, width / 7);
  return { size, floor: height - 12, start: size * 0.6, end: width - size * 1.05, mat: size * 0.2 };
}

function doubleMiniLayout(width, height) {
  const size = Math.min(height * 0.31, width / 8.6);
  const floor = height - 12;
  const mat = size * 0.2;
  const end = width - size * 1.05;
  const spread = Math.min(1, width / size / 10);
  const bedX = end - size * 2.7 * spread;
  const mountX = bedX - size * 1.5 * spread;
  return {
    size, floor, mat, start: size * 0.6, takeOff: mountX - size * 1.05 * spread, spread,
    mount: [mountX, floor - size * 0.27], bed: [bedX, floor - size * 0.42], landing: [end, floor - mat],
    riseIn: size * 1.05, riseOut: size * 1.3,
  };
}

function bar(ctx, x, y, width, height, fill) {
  ctx.fillStyle = fill;
  ctx.fillRect(x, y, width, height);
}

function drawMat(ctx, width, path) {
  const { size, floor, mat } = path;
  const x = width - size * 2.1;
  bar(ctx, x, floor - mat, size * 2.1, mat + 12, '#1f4fd8');
  bar(ctx, x, floor - mat, size * 2.1, 3, '#7f9bff');
  bar(ctx, x + size * 0.55, floor - mat, size * 1.05, 3, '#fff');
}

function drawTrack(ctx, width, path) {
  bar(ctx, 0, path.floor, width, 12, '#d81e3a');
  bar(ctx, 0, path.floor, width, 2, '#a8142c');
  bar(ctx, 0, path.floor + 5, width, 2, '#fff');
  drawMat(ctx, width, path);
}

function drawDoubleMini(ctx, width, path, now) {
  const { size, floor, mount, bed, spread } = path;
  const press = (name) => (now.pressed === name ? now.press * size * 0.1 : 0);
  bar(ctx, 0, floor + 4, width, 8, '#0f23a0');
  bar(ctx, 0, floor, path.takeOff + size * 0.2, 5, '#2f62f2');
  for (let x = size * 0.4; x < path.takeOff; x += size) bar(ctx, x, floor + 1, size * 0.4, 1.5, '#fff');
  const low = [mount[0] - size * 0.42 * spread, floor - size * 0.12];
  const knee = [mount[0] + size * 0.42 * spread, bed[1]];
  const endX = bed[0] + size * 0.62 * spread;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#8d97b5';
  ctx.lineWidth = Math.max(2, size * 0.05);
  ctx.beginPath();
  [knee[0], bed[0] + size * 0.35 * spread].forEach((x) => {
    ctx.moveTo(x - size * 0.12, floor + 3);
    ctx.lineTo(x, bed[1] + 5);
    ctx.lineTo(x + size * 0.12, floor + 3);
  });
  ctx.stroke();
  const trace = (colour, thick, lift, bend) => {
    ctx.strokeStyle = colour;
    ctx.lineWidth = thick;
    ctx.beginPath();
    ctx.moveTo(low[0], low[1] - lift);
    ctx.quadraticCurveTo(mount[0], mount[1] - lift + bend * press('mount') * 2, knee[0], knee[1] - lift);
    ctx.quadraticCurveTo(bed[0], bed[1] - lift + bend * press('bed') * 2, endX, bed[1] - lift);
    ctx.stroke();
  };
  trace('#1f4fd8', size * 0.15, -size * 0.1, 0);
  trace('#0a0f3c', Math.max(5, size * 0.11), 0, 1);
  trace(RED, Math.max(2.5, size * 0.055), 0, 1);
  drawBedCloth(ctx, trace, path);
  drawMat(ctx, width, path);
}

// white cloth over the red edge: only the two red marks stay visible
function drawBedCloth(ctx, trace, path) {
  const { size } = path;
  ctx.save();
  ctx.beginPath();
  const marks = [path.bed[0] - size * 0.3 * path.spread, path.bed[0] + size * 0.3 * path.spread];
  ctx.rect(0, 0, marks[0] - 2, FAR);
  ctx.rect(marks[0] + 2, 0, marks[1] - marks[0] - 4, FAR);
  ctx.rect(marks[1] + 2, 0, FAR, FAR);
  ctx.clip();
  trace('#fff', Math.max(2.5, size * 0.055), 0, 1);
  ctx.restore();
}

function drawTrampoline(ctx, width, path, now) {
  ctx.lineCap = 'butt';
  ctx.fillStyle = 'rgba(0,15,60,.1)';
  ctx.beginPath();
  ctx.ellipse(path.x, path.front + path.bedWidth * BED.leg, path.bedWidth * 0.56, 5, 0, 0, 7);
  ctx.fill();
  eras.bed(ctx, path.x, path.front, path.bedWidth, { ...BED, dip: now.press || 0 });
}

export const APPARATUS = {
  tra: { pass: trampoline, layout: trampolineLayout, draw: drawTrampoline },
  dmt: { pass: doubleMini, layout: doubleMiniLayout, draw: drawDoubleMini },
  tum: { pass: tumbling, layout: tumblingLayout, draw: drawTrack },
};
