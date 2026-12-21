// Athlete page: ten jumps that last exactly the best time of flight of the athlete, in real time.
// The number comes from the data of the site. Only the drawing is worked out here: equal jumps, height from the time in the air.
import { Stage, arc, clamp, ease, eras, mix, still } from './pen.js';

const JUMPS = 10; // a routine has ten skills
const TOUCH = 0.3; // seconds on the bed between two jumps, for the drawing only
const GRAVITY = 9.81;
const TALL = 1.75; // metres, the athlete of the drawing
const SKILLS = [['tuck', 2, 325], ['pike', 1, 300], ['straight', 1, 180]];
const BED = {
  depth: 0.13, leg: 0.12, frame: '#aebbe8', pad: '#2f62f2', under: '#0a1a72', mesh: '#fff', spring: '#cdd6f2', mark: '#e60046',
};

function poseIn(shape, t) {
  const { POSES, blend } = eras;
  if (t < 0.3) return blend(POSES.up, POSES[shape], ease((t - 0.08) / 0.2));
  return t < 0.72 ? POSES[shape] : blend(POSES[shape], POSES.up, ease((t - 0.72) / 0.2));
}

// the rotation passes slowly through its best picture at the top of the jump
function turnIn(turns, hold, t) {
  const top = (turns - 1) * 360 + hold;
  return t < 0.5 ? top * ease(t / 0.5) ** 0.8 : mix(top, turns * 360, ((t - 0.5) / 0.5) ** 1.6);
}

function heightScale(ctx, { x, top, width, metre, reach, right }) {
  ctx.font = "700 13px 'Inter Tight', sans-serif";
  for (let metres = 1; metres <= 4; metres += 1) {
    const y = top - metres * metre - reach;
    ctx.fillStyle = 'rgba(255,255,255,.2)';
    ctx.fillRect(x - width / 2, y, width, 1);
    ctx.fillStyle = '#cdd8ff';
    ctx.fillText(`${metres} m`, Math.min(x + width * 0.52, right - 34), y + 4);
  }
}

export function flightTime({ name, seconds, where, woman }) {
  const panel = document.createElement('section');
  panel.className = 'ft-panel';
  panel.innerHTML = `<div class="ft-text"><h4>Time of flight <small>in real time</small></h4>
<div class="ft-clock"><b></b><i>s</i></div><div class="ft-jumps">${'<i></i>'.repeat(JUMPS)}</div><p class="ft-where"></p>
<div class="ft-buttons"><button type="button" data-do="again">Jump again</button>
<button type="button" data-do="fast" aria-pressed="false">Speed ×3</button></div></div>
<canvas role="img"></canvas>
<p class="ft-note">Estimate: every jump lasts the average of the routine, because the time of each jump is not in our data.
The height is worked out from that time. The clock only counts in the air, as in competition.</p>`;
  const canvas = panel.querySelector('canvas');
  canvas.setAttribute('aria-label', `Ten jumps with the best time of flight of ${name}: ${seconds.toFixed(2)} seconds`);
  panel.querySelector('.ft-where').textContent = where;
  const clock = panel.querySelector('.ft-clock b');
  const marks = [...panel.querySelectorAll('.ft-jumps i')];

  const air = seconds / JUMPS;
  const peak = (GRAVITY * air * air) / 8;
  const cycle = air + TOUCH;
  let elapsed = still ? JUMPS * cycle : 0;
  let speed = 1;

  function draw(ctx, stage, passed) {
    elapsed += passed * speed;
    const over = elapsed >= JUMPS * cycle;
    const index = Math.min(JUMPS - 1, Math.floor(elapsed / cycle));
    const inside = elapsed - index * cycle;
    const pressing = !over && inside < TOUCH ? Math.sin((Math.PI * inside) / TOUCH) : 0;
    const t = over ? 0 : clamp((inside - TOUCH) / air);
    clock.textContent = (over ? seconds : (index + t) * air).toFixed(2);
    marks.forEach((mark, n) => mark.classList.toggle('on', over || n < index || (n === index && t > 0.97)));

    const narrow = stage.width < 620;
    const width = Math.min(stage.width * (narrow ? 0.72 : 0.5), 500);
    const x = narrow ? stage.width * 0.46 : stage.width * 0.68;
    const floor = stage.height * 0.88;
    const metre = (stage.height * 0.8) / (peak + TALL);
    const size = TALL * metre;
    const top = floor - width * 0.065;
    heightScale(ctx, { x, top, width, metre, reach: size * 0.62, right: stage.width });
    eras.bed(ctx, x, floor, width, { ...BED, dip: pressing * 1.1 });

    const [shape, turns, hold] = SKILLS[index % SKILLS.length];
    const { POSES, blend } = eras;
    const pose = t > 0 ? poseIn(shape, t) : blend(POSES.up, POSES.crouch, pressing * 0.35);
    const feet = top - peak * arc(t) * metre + pressing * width * 0.09;
    const drift = over ? 0 : Math.sin(index * 2.4) * width * 0.03;
    const turn = t > 0 ? turnIn(turns, hold, t) : 0;
    eras.athlete(ctx, x + drift, feet - size * 0.66, size, turn, pose, { woman, hair: woman ? 'bun' : '' });
    return !over;
  }

  const stage = new Stage(canvas, draw);
  panel.addEventListener('click', (event) => {
    const button = event.target.closest('[data-do]');
    if (!button) return;
    if (button.dataset.do === 'again') elapsed = 0;
    else {
      speed = speed === 1 ? 3 : 1;
      button.setAttribute('aria-pressed', String(speed === 3));
    }
    stage.wake();
  });
  return panel;
}
