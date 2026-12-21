// Home page, "the path of a proposal": a gymnast does the double mini pass and each phase lights its step.
// Drawn over the double mini of the page, in the same coordinates (1200 x 300), with room above for the salto.
import { Stage, clamp, mix, still } from './pen.js';
import { drawGymnast } from './gymnast.js';
import { DMT_STAGES, doubleMini } from './passes.js';

const DRAWING = { width: 1200, height: 300, above: 70 };
const PATH = {
  size: 112, floor: 234, start: 40, takeOff: 508, mount: [604, 200], bed: [752, 186], landing: [1040, 196], riseIn: 62, riseOut: 104,
};
// seconds at which each moment of the pass happens: the run gathers speed, the salto hangs in the air
const CLOCK = [
  [0, 0], [1.85, DMT_STAGES.run], [2.12, DMT_STAGES.hurdle], [2.28, DMT_STAGES.mount], [3.14, DMT_STAGES.flight],
  [3.32, DMT_STAGES.bed], [4.52, DMT_STAGES.landing], [5.5, 1], [7.6, 1],
];
const STEP_STARTS = [0, 2.12, 3.14, 4.52];

function progressAt(seconds) {
  const next = CLOCK.findIndex((entry) => entry[0] > seconds);
  if (next < 1) return 1;
  const [a, b] = [CLOCK[next - 1], CLOCK[next]];
  const t = (seconds - a[0]) / (b[0] - a[0]);
  return mix(a[1], b[1], next === 1 ? t ** 1.35 : t);
}

function mountPath(box) {
  const drawing = box.querySelector('.dmtsvg');
  const steps = [...box.querySelectorAll('.dstep')];
  const holder = document.createElement('div');
  const canvas = document.createElement('canvas');
  const scene = document.createElement('div');
  holder.className = 'pp-holder';
  scene.className = 'pp-scene';
  drawing.replaceWith(holder);
  scene.append(drawing, canvas);
  holder.append(scene);
  box.classList.add('pp-on');
  let seconds = still ? CLOCK[CLOCK.length - 2][0] : 0;

  function draw(ctx, stage, passed) {
    seconds = (seconds + passed) % CLOCK[CLOCK.length - 1][0];
    const scale = stage.width / DRAWING.width;
    ctx.scale(scale, scale);
    ctx.translate(0, DRAWING.above);
    const now = doubleMini.at(clamp(progressAt(seconds)), PATH, 0);
    drawGymnast(ctx, now.x, now.y, PATH.size, now.pose, now);
    // on phones the drawing is wider than the screen and the view follows the athlete
    const hidden = stage.width - holder.clientWidth;
    const ahead = hidden > 1 ? clamp(now.x * scale - holder.clientWidth * 0.42, 0, hidden) : 0;
    scene.style.transform = ahead ? `translateX(${-ahead}px)` : '';
    const active = STEP_STARTS.filter((start) => seconds >= start).length - 1;
    steps.forEach((step, index) => step.classList.toggle('on', index === active));
    return !still;
  }

  const stage = new Stage(canvas, draw);
  steps.forEach((step, index) => {
    step.onclick = () => {
      seconds = still ? STEP_STARTS[index] + (index === 3 ? 0.9 : 0.05) : STEP_STARTS[index];
      stage.paint(0);
      stage.wake();
    };
  });
}

document.querySelectorAll('.dmtbox').forEach(mountPath);
