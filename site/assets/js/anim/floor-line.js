// The line along the bottom of every page: a gymnast crosses the apparatus as the page scrolls.
// Tumbling, double mini or trampoline: the discipline of the page, or the one chosen on it.
import { Stage, RED, clamp, mix, still } from './pen.js';
import { drawGymnast } from './gymnast.js';
import { doubleMini, trampoline, tumbling } from './passes.js';

const PAGE_DISCIPLINE = {
  home: 'tum', tum: 'tum', hof: 'tum', news: 'tum', votes: 'tum', awards: 'tum',
  dmt: 'dmt', roadmap: 'dmt', submit: 'dmt', proposals: 'dmt', commission: 'dmt', live: 'dmt', race: 'dmt', data: 'dmt',
};
const DEFAULT_DISCIPLINE = 'tra';
const CHOSEN = '.chip2.on, .dsel.on, .sx, .hm-pt .on';
const NAMES = { tra: 'tra', syn: 'tra', dmt: 'dmt', tum: 'tum' };
const PASSES = { tra: trampoline, dmt: doubleMini, tum: tumbling };
const SETTLE_AFTER = 0.18; // seconds without scrolling before the athlete finishes the skill

const box = document.createElement('div');
box.className = 'fl-line';
box.setAttribute('aria-hidden', 'true');
const canvas = document.createElement('canvas');
box.append(canvas);

let discipline = 'tum';
let path = null;
let target = 0;
let shown = 0;
let quiet = 0;
let idle = 1;

function chosenDiscipline() {
  const page = document.querySelector('.var.on');
  const names = [...(page ? page.querySelectorAll(CHOSEN) : [])].flatMap((element) => {
    if (!element.offsetParent) return [];
    const { t, d, rd } = element.dataset;
    return [t, d, rd, (element.className.match(/\bsx-(tra|dmt|tum)\b/) || [])[1]];
  });
  const found = names.map((name) => NAMES[String(name).toLowerCase()]).find(Boolean);
  return found || PAGE_DISCIPLINE[TAC_ROUTE()] || DEFAULT_DISCIPLINE;
}

function layout(width, height) {
  const size = height * 0.4;
  const floor = height - 12;
  if (discipline === 'tra') {
    return { size, floor: floor - 6, start: size * 0.7, end: width - size * 0.9, rise: height - size * 1.55 - 18, give: 7 };
  }
  const mat = size * 0.2;
  const end = width - size * 1.05;
  if (discipline === 'tum') return { size, floor, start: size * 0.6, end, mat };
  const spread = Math.min(1, width / size / 11);
  const bedX = end - size * 2.7 * spread;
  const mountX = bedX - size * 1.45 * spread;
  const top = floor - size * 0.42;
  return {
    size, floor, mat, start: size * 0.6, takeOff: mountX - size * 0.95 * spread, spread,
    mount: [mountX, floor - size * 0.27], bed: [bedX, top], landing: [end, floor - mat],
    riseIn: size * 0.5, riseOut: size * 0.95,
  };
}

function bar(ctx, x, y, width, height, fill) {
  ctx.fillStyle = fill;
  ctx.fillRect(x, y, width, height);
}

function drawMat(ctx, width) {
  const { size, floor, mat } = path;
  const x = width - size * 2.1;
  bar(ctx, x, floor - mat, size * 2.1, mat + 12, '#1f4fd8');
  bar(ctx, x, floor - mat, size * 2.1, 3, '#7f9bff');
  bar(ctx, x + size * 0.55, floor - mat, size * 1.05, 3, '#fff');
}

function drawTrack(ctx, width) {
  bar(ctx, 0, path.floor, width, 12, '#d81e3a');
  bar(ctx, 0, path.floor, width, 2, '#a8142c');
  bar(ctx, 0, path.floor + 5, width, 2, '#fff');
  drawMat(ctx, width);
}

function drawDoubleMini(ctx, width, now) {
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
  drawBedCloth(ctx, trace, size);
  drawMat(ctx, width);
}

// white cloth over the red edge: only the two red marks stay visible
function drawBedCloth(ctx, trace, size) {
  ctx.save();
  ctx.beginPath();
  const marks = [path.bed[0] - size * 0.3 * path.spread, path.bed[0] + size * 0.3 * path.spread];
  ctx.rect(0, 0, marks[0] - 2, canvas.height);
  ctx.rect(marks[0] + 2, 0, marks[1] - marks[0] - 4, canvas.height);
  ctx.rect(marks[1] + 2, 0, canvas.width, canvas.height);
  ctx.clip();
  trace('#fff', Math.max(2.5, size * 0.055), 0, 1);
  ctx.restore();
}

function drawTrampoline(ctx, width, now) {
  const { floor, size, give } = path;
  const reach = size * 1.1;
  const sink = (x) => {
    const near = 1 - Math.abs(x - now.x) / reach;
    return near > 0 ? (now.press || 0) * give * near * near * (3 - 2 * near) : 0;
  };
  bar(ctx, 0, floor + 6, width, 8, '#dfe6f8');
  bar(ctx, 0, floor + 13, width, 8, '#1f4fd8');
  bar(ctx, 0, floor + 13, width, 1.5, '#7f9bff');
  ctx.strokeStyle = '#8d97b5';
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  for (let x = 5; x < width; x += 11) {
    const top = floor + 3 + sink(x);
    ctx.moveTo(x, top);
    [0.25, 0.5, 0.75].forEach((t, i) => ctx.lineTo(x + (i % 2 ? -2 : 2), mix(top, floor + 14, t)));
    ctx.lineTo(x, floor + 14);
  }
  ctx.stroke();
  const cloth = (from, to, colour) => {
    ctx.strokeStyle = colour;
    ctx.lineWidth = 4;
    ctx.beginPath();
    for (let x = from; x <= to; x += 4) ctx.lineTo(x, floor + 2 + sink(x));
    ctx.stroke();
  };
  cloth(-4, width + 4, '#0a0f3c');
  ctx.save();
  ctx.translate(0, -0.8);
  cloth(-4, width + 4, '#fff');
  [0.25, 0.75].forEach((t) => cloth(width * t - 9, width * t + 9, RED));
  cloth(width / 2 - 18, width / 2 + 18, RED);
  ctx.restore();
}

const FLOORS = { tra: drawTrampoline, dmt: drawDoubleMini, tum: drawTrack };

function draw(ctx, stage, seconds) {
  if (!path) path = layout(stage.width, stage.height);
  const pass = PASSES[discipline];
  quiet += seconds;
  const settled = quiet > SETTLE_AFTER;
  const goal = settled ? pass.rest(target, path) : target;
  shown = Math.abs(goal - shown) < 0.0004 ? goal : mix(shown, goal, 1 - Math.exp(-seconds * 9));
  idle = clamp(idle + (settled && shown === goal ? seconds * 5 : -seconds * 8));
  const now = pass.at(shown, path, idle);
  FLOORS[discipline](ctx, stage.width, now);
  drawGymnast(ctx, now.x, now.y, path.size, now.pose, now);
  return !(settled && shown === goal && idle === 1);
}

const stage = new Stage(canvas, draw);

function read() {
  const room = document.documentElement.scrollHeight - innerHeight;
  const next = room > 0 ? clamp(scrollY / room) : 0;
  if (next === target) return;
  target = next;
  quiet = 0;
  stage.wake();
}

function choose() {
  const next = chosenDiscipline();
  if (next !== discipline) {
    discipline = next;
    path = null;
    stage.paint(0);
  }
  read();
}

if (!still) {
  document.body.append(box);
  document.body.classList.add('fl-on');
  new ResizeObserver(() => { path = null; stage.wake(); }).observe(canvas);
  addEventListener('scroll', read, { passive: true });
  addEventListener('resize', read);
  addEventListener('tac:route', () => requestAnimationFrame(() => { shown = 0; choose(); }));
  document.addEventListener('click', () => setTimeout(choose, 60));
  choose();
}
