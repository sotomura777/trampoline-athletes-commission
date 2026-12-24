// Ten jumps against the 200 metres, on two lines of time. The button runs them in real time.
import { INK, RED, Stage, arc, clamp, eras } from '../../anim/pen.js';
import { drawGymnast, running } from '../../anim/gymnast.js';
import { PAD, look } from './look.js';
import { words } from './scenery.js';

const JUMPS = 10;
const LANDED = 0.86; // the last jump is drawn just before the end, when the race is over
const seconds = (value) => `${(value + 1e-6).toFixed(2)} s`; // 19.685 is written 19.69, as in the results

function drawJumps(ctx, view, clock, at, whole) {
  const [bed, high] = [view.height * 0.5, view.height * 0.3];
  const each = whole / JUMPS;
  ctx.lineWidth = 3;
  for (let i = 0; i < JUMPS; i++) {
    for (const [part, color] of [[1, '#b3c0ee'], [clamp((clock - i * each) / each), RED]]) {
      ctx.beginPath();
      for (let k = 0; k <= 24; k++) ctx.lineTo(at((i + (k / 24) * part) * each), bed - high * arc((k / 24) * part));
      ctx.strokeStyle = color;
      ctx.stroke();
    }
    ctx.fillStyle = PAD;
    ctx.fillRect(at(i * each) + 3, bed + 2, at(each) - at(0) - 6, 7);
  }
}

function drawJumper(ctx, view, clock, at, whole, size) {
  const each = whole / JUMPS;
  const over = clock >= whole;
  const t = over ? LANDED : (clock % each) / each;
  const jump = over ? JUMPS - 1 : Math.floor(clock / each);
  const y = view.height * 0.5 - view.height * 0.3 * arc(t) - size * 0.4;
  eras.athlete(ctx, at((jump + t) * each), y, size, 360 * t, eras.blend(eras.POSES.up, eras.POSES.tuck, arc(t)), look(false));
}

function drawTrack(ctx, left, end, lane) {
  ctx.fillStyle = '#e8734a';
  ctx.fillRect(left, lane - 6, end - left, 22);
  ctx.fillStyle = '#fff';
  ctx.fillRect(left, lane + 4, end - left, 2);
  for (let k = 0; k < 4; k++) {
    ctx.fillStyle = k % 2 ? '#fff' : INK;
    ctx.fillRect(end - 6, lane - 6 + k * 5.5, 6, 5.5);
  }
}

export function startRace(band, { race }) {
  const button = band.querySelector('.bf-go');
  let clock = race.gymnast;
  const stage = new Stage(band.querySelector('canvas'), (ctx, view, passed) => {
    clock = Math.min(race.gymnast, clock + passed);
    const phone = view.width < 700;
    const left = phone ? 20 : 4;
    const at = (time) => left + (time / race.gymnast) * (view.width - left - (phone ? 26 : 60));
    const lane = view.height * 0.84;
    const run = Math.min(clock, race.runner);
    const size = phone ? 46 : 74;
    const letter = phone ? 18 : 24;
    drawJumps(ctx, view, clock, at, race.gymnast);
    drawTrack(ctx, left, at(race.runner), lane);
    const { hips, pose } = running(run * 2.1);
    drawGymnast(ctx, Math.max(at(run), left + size * 0.3), lane - hips * size, size, pose);
    drawJumper(ctx, view, clock, at, race.gymnast, size);
    words(ctx, 'Gao Lei, ten jumps', left, 22, letter);
    words(ctx, seconds(clock), left, 22 + letter * 1.35, letter * 1.5, { big: true, color: RED });
    const above = lane - size - 12;
    words(ctx, 'Usain Bolt, 200 metres', left, above, letter);
    words(ctx, seconds(run), left + ctx.measureText('Usain Bolt, 200 metres ').width, above, letter * 1.5, { big: true });
    button.textContent = clock >= race.runner ? 'Race in real time' : 'Start again';
    return clock < race.gymnast;
  });
  button.addEventListener('click', () => {
    clock = 0;
    stage.paint(0);
    stage.wake();
  });
  return stage;
}
