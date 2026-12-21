// Phones and tablets: nothing floats over the text. The gymnast waits at the end of the page and does one short pass
// when the reader gets there; a touch repeats it.
import { Stage, clamp, mix, still } from './pen.js';
import { drawGymnast } from './gymnast.js';
import { APPARATUS } from './apparatus.js';
import { chosenDiscipline } from './discipline.js';
import { DMT_STAGES } from './passes.js';

// [seconds, how far the pass is]: the run gathers speed, the salto hangs in the air
const CLOCKS = {
  tra: [[0, 0], [0.3, 0], [6.3, 0.4]],
  tum: [[0, 0], [1.1, 0.2], [3.7, 0.84], [4.8, 0.965], [5.6, 1]],
  dmt: [
    [0, 0], [1.4, DMT_STAGES.run], [1.75, DMT_STAGES.hurdle], [1.95, DMT_STAGES.mount], [3, DMT_STAGES.flight],
    [3.2, DMT_STAGES.bed], [4.4, DMT_STAGES.landing], [5.4, 1],
  ],
};
const STAND = 0.4; // seconds to come to a stand after the last skill

function progressAt(clock, seconds) {
  const next = clock.findIndex((entry) => entry[0] > seconds);
  if (next < 1) return clock[clock.length - 1][1];
  const [a, b] = [clock[next - 1], clock[next]];
  return mix(a[1], b[1], (seconds - a[0]) / (b[0] - a[0]));
}

const box = document.createElement('div');
box.className = 'fl-end';
box.setAttribute('aria-hidden', 'true');
const canvas = document.createElement('canvas');
box.append(canvas);
let discipline = chosenDiscipline();
let seconds = 0;

function draw(ctx, stage, passed) {
  const { pass, layout, draw: drawApparatus } = APPARATUS[discipline];
  const clock = CLOCKS[discipline];
  const last = clock[clock.length - 1][0];
  seconds = Math.min(last + STAND, seconds + passed);
  const path = layout(stage.width, stage.height);
  const now = pass.at(progressAt(clock, seconds), path, clamp((seconds - last) / STAND));
  drawApparatus(ctx, stage.width, path, now);
  drawGymnast(ctx, now.x, now.y, path.size, now.pose, now);
  return seconds < last + STAND;
}

function restart(stage) {
  seconds = 0;
  discipline = chosenDiscipline();
  stage.paint(0);
  stage.wake();
}

const footer = document.querySelector('footer');
if (!still && footer) {
  footer.before(box);
  const stage = new Stage(canvas, draw);
  addEventListener('tac:route', () => requestAnimationFrame(() => restart(stage)));
  document.addEventListener('click', () => setTimeout(() => { if (chosenDiscipline() !== discipline) restart(stage); }, 60));
  canvas.addEventListener('click', () => restart(stage));
}
