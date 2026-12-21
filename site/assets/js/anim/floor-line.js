// The gymnast that follows the scroll, on computers. Tumbling and double mini cross the bottom of the screen;
// the trampoline stands in the corner and the gymnast jumps up and down. When the page stops, everything fades away.
import { Stage, clamp, mix, still } from './pen.js';
import { drawGymnast } from './gymnast.js';
import { APPARATUS } from './apparatus.js';
import { chosenDiscipline } from './discipline.js';

const WIDE = matchMedia('(min-width: 1241px)'); // on phones the gymnast waits at the end of the page: page-end.js
const SETTLE_AFTER = 0.18; // seconds without scrolling before the athlete finishes the skill
const LEAVE_AFTER = 1.1; // seconds standing still before it fades

const box = document.createElement('div');
box.setAttribute('aria-hidden', 'true');
const canvas = document.createElement('canvas');
box.append(canvas);

let discipline = chosenDiscipline();
let path = null;
let target = 0;
let shown = 0;
let quiet = 0;
let idle = 1;

function draw(ctx, stage, seconds) {
  const { pass, layout, draw: drawApparatus } = APPARATUS[discipline];
  if (!path) path = layout(stage.width, stage.height);
  quiet += seconds;
  const settled = quiet > SETTLE_AFTER;
  const goal = settled ? pass.rest(target, path) : target;
  shown = Math.abs(goal - shown) < 0.0004 ? goal : mix(shown, goal, 1 - Math.exp(-seconds * 9));
  idle = clamp(idle + (settled && shown === goal ? seconds * 5 : -seconds * 8));
  const now = pass.at(shown, path, idle);
  drawApparatus(ctx, stage.width, path, now);
  drawGymnast(ctx, now.x, now.y, path.size, now.pose, now);
  const finished = settled && shown === goal && idle === 1 && quiet > LEAVE_AFTER;
  if (finished) box.classList.remove('fl-seen');
  return !finished;
}

const stage = new Stage(canvas, draw);

function dress() {
  box.className = `fl-line fl-${discipline}`;
  path = null;
}

function read() {
  const room = document.documentElement.scrollHeight - innerHeight;
  const next = room > 0 ? clamp(scrollY / room) : 0;
  if (next === target) return;
  target = next;
  quiet = 0;
  if (!WIDE.matches) return;
  box.classList.add('fl-seen');
  stage.wake();
}

function choose() {
  const next = chosenDiscipline();
  if (next === discipline) return;
  discipline = next;
  dress();
}

// a new page starts at the top, with nothing on the screen until it scrolls
function restart() {
  choose();
  shown = 0;
  target = 0;
  box.classList.remove('fl-seen');
}

if (!still) {
  dress();
  document.body.append(box);
  document.body.classList.add('fl-on');
  new ResizeObserver(() => { path = null; stage.wake(); }).observe(canvas);
  addEventListener('scroll', read, { passive: true });
  addEventListener('tac:route', () => requestAnimationFrame(restart));
  document.addEventListener('click', () => setTimeout(choose, 60));
}
