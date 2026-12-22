// One jump, one feat: the athlete jumps (or does a pass) on the apparatus of the discipline and the next feat arrives.
import { INK, RED, Stage, clamp, eras, mix, still } from '../anim/pen.js';
import { drawGymnast } from '../anim/gymnast.js';
import { APPARATUS } from '../anim/apparatus.js';
import { DMT_STAGES } from '../anim/passes.js';
import { contactAt, drawJump } from './athlete.js';
import { DISCIPLINES, chips, words } from './words.js';

const GROUNDS = ['#bfe3ff', '#ffdca3', '#dfe6ff', '#ffc9b5'];
const TOPS = [RED, '#1f4fd8', '#0f7a4d', '#ffffff'];
const SHAPES = ['tuck', 'pike', 'straight'];
const BED = { frame: INK, pad: '#1d36c9', under: '#8fb4e8', mesh: '#fff', spring: '#f5f8ff', mark: RED, fine: 44, leg: 0.16, depth: 0.24 };
const JUMP_SECONDS = 1.7;
const STAND_SECONDS = 0.4;
const WORDS_AFTER = 420; // milliseconds: the words change while the athlete is in the air
const ZOOM = 1.45; // the pass is drawn nearer than on the other pages, because here it is the picture
// [seconds, how far the pass is]
const PASSES = {
  TUM: [[0, 0], [1, 0.2], [3.2, 0.84], [4.1, 0.965], [4.8, 1]],
  DMT: [
    [0, 0], [1.1, DMT_STAGES.run], [1.4, DMT_STAGES.hurdle], [1.6, DMT_STAGES.mount], [2.5, DMT_STAGES.flight], [2.7, DMT_STAGES.bed],
    [3.7, DMT_STAGES.landing], [4.5, 1],
  ],
};

function progressAt(steps, seconds) {
  const next = steps.findIndex((step) => step[0] > seconds);
  if (next < 1) return seconds > 0 ? 1 : 0;
  const [a, b] = [steps[next - 1], steps[next]];
  return mix(a[1], b[1], (seconds - a[0]) / (b[0] - a[0]));
}

function drawPass(ctx, stage, discipline, seconds) {
  const { pass, layout, draw } = APPARATUS[discipline.toLowerCase()];
  const steps = PASSES[discipline];
  const last = steps[steps.length - 1][0];
  const width = stage.width / ZOOM;
  const height = Math.min(stage.height * 0.62, stage.width * 0.6) / ZOOM;
  const path = layout(width, height);
  const now = pass.at(progressAt(steps, seconds), path, clamp((seconds - last) / STAND_SECONDS));
  ctx.save();
  ctx.translate(0, stage.height * 0.76 - height * ZOOM);
  ctx.scale(ZOOM, ZOOM);
  draw(ctx, width, path, now);
  drawGymnast(ctx, now.x, now.y, path.size, now.pose, now);
  ctx.restore();
  return seconds < last + STAND_SECONDS;
}

function drawOnBed(ctx, stage, { pair, woman, at, seconds }) {
  const width = Math.min(stage.width * 0.86, stage.height * 1.05);
  const front = stage.height - width * 0.2;
  const t = clamp(seconds / JUMP_SECONDS);
  const contact = contactAt(t);
  const pressed = t < 1 ? contact : 0;
  const size = Math.min(width * 0.52, stage.height * 0.42) * (pair ? 0.84 : 1);
  eras.bed(ctx, stage.width / 2, front, width, { ...BED, dip: pressed });
  for (const side of pair ? [-1, 1] : [0]) {
    drawJump(ctx, {
      x: stage.width / 2 + side * width * 0.21, floor: front - (width * BED.depth) / 2 + pressed * width * 0.05, size, top: 1.04, t,
      shape: SHAPES[at % SHAPES.length], look: { woman, hair: woman ? 'bun' : '', top: TOPS[at % TOPS.length] },
    });
  }
  return t < 1;
}

export function startJumps(root, jumps, byId) {
  const decks = Object.entries(DISCIPLINES).filter(([discipline]) => jumps[discipline].length);
  let [discipline] = decks[0];
  let at = 0;
  let seconds = JUMP_SECONDS;
  root.innerHTML = `<header><h2>More feats, one jump at a time</h2>${chips(decks, discipline, 'Discipline')}</header>
    <canvas aria-hidden="true"></canvas><div class="ft-say" aria-live="polite"></div>`;
  const say = root.querySelector('.ft-say');
  const isPass = () => discipline in PASSES;
  const current = () => jumps[discipline][at];

  function write() {
    const { id, big } = current();
    root.style.setProperty('--ft-ground', GROUNDS[at % GROUNDS.length]);
    say.innerHTML = `<div class="ft-big${big.length > 4 ? ' ft-long' : ''}">${big}</div>${words(byId.get(id))}
      <p class="ft-next"><button type="button">${isPass() ? 'Next pass' : 'Next jump'}</button>
      <span>${at + 1} of ${jumps[discipline].length}</span></p>`;
  }

  const stage = new Stage(root.querySelector('canvas'), (ctx, view, passed) => {
    seconds += still ? Infinity : passed;
    if (isPass()) return drawPass(ctx, view, discipline, seconds);
    return drawOnBed(ctx, view, { pair: discipline === 'SYN', woman: byId.get(current().id).gender !== 'Men', at, seconds });
  });

  function go(next, keepFocus) {
    at = (next + jumps[discipline].length) % jumps[discipline].length;
    seconds = 0;
    stage.paint(0);
    stage.wake();
    say.classList.add('ft-leaving');
    setTimeout(() => {
      write();
      say.classList.remove('ft-leaving');
      if (keepFocus) say.querySelector('button').focus({ preventScroll: true });
    }, still ? 0 : WORDS_AFTER);
  }

  root.addEventListener('click', (event) => {
    const chip = event.target.closest('.ft-chips button');
    if (chip) {
      discipline = chip.dataset.value;
      root.querySelectorAll('.ft-chips button').forEach((button) => button.setAttribute('aria-pressed', button === chip));
      go(0);
    } else if (event.target.closest('.ft-next button')) go(at + 1, true);
    else if (event.target.closest('canvas')) go(at + 1);
  });
  write();
}
