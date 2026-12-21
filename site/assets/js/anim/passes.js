// The three passes a gymnast does while the page scrolls or a proposal advances: tumbling, double mini and trampoline.
// Each function receives how far the pass is (0 to 1) and says where the hips are (pixels), the pose, the rotation and the side.
import { POSE, STRIDE_LENGTH, between, hipsFrom, balance, running, standing } from './gymnast.js';
import { arc, clamp, ease, mix, part } from './pen.js';

const place = (x, y, pose, more = {}) => ({ x, y, pose, turn: 0, face: 1, ...more });

// a run along the floor; idle 0..1 brings the athlete to a stand when the page stops
function run(from, to, t, size, floor, idle) {
  const distance = (to - from) * t;
  const { hips, pose } = running(distance / size / STRIDE_LENGTH, 1 - ease(t * 3));
  const calm = between(pose, POSE.stand, ease(idle));
  return place(from + distance, floor - mix(hips, standing(calm), ease(idle)) * size, calm);
}

// landing on the feet: the knees absorb, then the athlete stands and salutes
function stick(x, floor, size, t, face = 1) {
  const pose = t < 0.35
    ? between(POSE.contact, POSE.absorb, ease(t / 0.35))
    : between(POSE.absorb, POSE.salute, ease((t - 0.35) / 0.5));
  return place(x, floor - standing(pose) * size, pose, { face });
}

// a flight between two contacts: straight at take-off, turning fast while the body is closed, open again before the landing
const CLOSED_FROM = 0.3;
const OPEN_FROM = 0.68;

function flightPose(shape, t) {
  if (t < CLOSED_FROM) return between(POSE.reach, POSE[shape], ease((t - 0.08) / (CLOSED_FROM - 0.08)));
  if (t < OPEN_FROM) return POSE[shape];
  if (t < 0.84) return between(POSE[shape], POSE.layout, ease((t - OPEN_FROM) / 0.16));
  return between(POSE.layout, POSE.contact, ease((t - 0.84) / 0.16));
}

const turned = (t) => (t < 0.14 ? 0.35 * t : t < 0.76 ? mix(0.049, 0.9, (t - 0.14) / 0.62) : mix(0.9, 1, ease((t - 0.76) / 0.24) ** 0.7));

// the middle of the weight follows the curve; turns are clockwise, a negative number is a salto backwards
function fly(from, to, rise, t, size, shape, turns, face = 1) {
  const pose = flightPose(shape, t);
  const height = (contact) => (standing(contact) - balance(contact)[1]) * size;
  const x = mix(from.x, to.x, t);
  const y = mix(from.y - height(POSE.reach), to.y - height(POSE.contact), t) - rise * arc(t);
  const turn = 360 * turns * turned(t);
  const [hipX, hipY] = hipsFrom(x, y, size, pose, turn, face);
  return place(hipX, hipY, pose, { turn, face });
}

// feet on the bed: it sinks under the athlete and gives the push back
function push(spot, t, size, depth) {
  const deep = Math.sin(Math.PI * t);
  const pose = t < 0.5 ? between(POSE.contact, POSE.load, ease(t * 2)) : between(POSE.load, POSE.reach, ease(t * 2 - 1));
  return place(spot.x, spot.y - standing(pose) * size + deep * depth, pose, { press: deep });
}

// ---------------------------------------------------------------- tumbling
const RUN_END = 0.2;
const LAST_START = 0.84;
const LAND_START = 0.965;
// [moment, turn, height of the hips, pose]: the whip has no hands on the floor, the flic and the round-off do
const WHIP = [
  [0, 0, 0.47, 'snap'], [0.2, 32, 0.54, 'arch'], [0.5, 188, 0.86, 'arch'], [0.78, 305, 0.68, 'snap'], [1, 360, 0.47, 'snap'],
];
const FLIC = [
  [0, 0, 0.47, 'snap'], [0.2, 40, 0.5, 'arch'], [0.46, 172, 0.61, 'arch'], [0.7, 262, 0.6, 'snap'], [1, 360, 0.47, 'snap'],
];
const ROUND_OFF = [
  [0, 0, 0.47, 'split'], [0.24, 62, 0.52, 'split'], [0.5, 180, 0.61, 'salute'], [0.74, 268, 0.6, 'snap'], [1, 360, 0.47, 'snap'],
];

function follow(frames, t) {
  const next = Math.max(1, frames.findIndex((frame) => frame[0] >= t));
  const [a, b] = [frames[next - 1], frames[next]];
  const k = part(t, a[0], b[0]);
  return { turn: mix(a[1], b[1], k), hips: mix(a[2], b[2], ease(k)), pose: between(POSE[a[3]], POSE[b[3]], ease(k)) };
}

export const tumbling = {
  skills: (path) => clamp(Math.round(((path.end - path.start) * (LAST_START - RUN_END)) / path.size / 1.9), 2, 9),

  at(progress, path, idle) {
    const { start, end, size, floor } = path;
    const xAt = (p) => mix(start, end, clamp(p / LAND_START));
    if (progress < RUN_END) return run(start, xAt(RUN_END), progress / RUN_END, size, floor, idle);
    if (progress < LAST_START) {
      const count = this.skills(path);
      const moment = part(progress, RUN_END, LAST_START) * count;
      const index = Math.min(count - 1, Math.floor(moment));
      const t = moment - index;
      const frames = index === 0 ? ROUND_OFF : index === count - 1 ? FLIC : WHIP;
      const { turn, hips, pose } = follow(frames, t);
      const calm = t < 0.02 || t > 0.98 ? idle : 0;
      const shown = between(pose, POSE.salute, ease(calm));
      const height = mix(hips, standing(shown), ease(calm));
      return place(xAt(progress), floor - height * size, shown, { turn, face: index === 0 && t < 0.5 ? 1 : -1 });
    }
    if (progress < LAND_START) {
      const from = { x: xAt(LAST_START), y: floor };
      return fly(from, { x: end, y: floor - path.mat }, size * 1.05, part(progress, LAST_START, LAND_START), size, 'tuck', 2, -1);
    }
    return stick(end, floor - path.mat, size, part(progress, LAND_START, 1), -1);
  },

  // where the athlete may stop when the page stops: running, on the feet between two skills, or landed
  rest(progress, path) {
    if (progress < RUN_END) return progress;
    if (progress > (LAST_START + LAND_START) / 2) return 1;
    const step = (LAST_START - RUN_END) / this.skills(path);
    return Math.min(LAST_START, RUN_END + Math.round((progress - RUN_END) / step) * step);
  },
};

// ---------------------------------------------------------------- double mini
// path: start, takeOff, mount [x, y], bed [x, y], landing [x, y], riseIn, riseOut
export const DMT_STAGES = { run: 0.5, hurdle: 0.57, mount: 0.6, flight: 0.76, bed: 0.79, landing: 0.96 };

export const doubleMini = {
  at(progress, path, idle) {
    const { start, takeOff, size, floor } = path;
    const s = DMT_STAGES;
    const mount = { x: path.mount[0], y: path.mount[1] };
    const bed = { x: path.bed[0], y: path.bed[1] };
    const landing = { x: path.landing[0], y: path.landing[1] };
    if (progress < s.run) return run(start, takeOff, progress / s.run, size, floor, idle);
    if (progress < s.hurdle) {
      const t = part(progress, s.run, s.hurdle);
      const step = running((takeOff - start) / size / STRIDE_LENGTH, 0);
      const pose = t < 0.5 ? between(step.pose, POSE.gather, ease(t * 2)) : between(POSE.gather, POSE.contact, ease(t * 2 - 1));
      const from = floor - step.hips * size;
      const to = mount.y - standing(POSE.contact) * size;
      return place(mix(takeOff, mount.x, t), mix(from, to, t) - arc(t) * size * 0.3, pose);
    }
    if (progress < s.mount) return { ...push(mount, part(progress, s.hurdle, s.mount), size, size * 0.1), pressed: 'mount' };
    if (progress < s.flight) return fly(mount, bed, path.riseIn, part(progress, s.mount, s.flight), size, 'tuck', 1);
    if (progress < s.bed) return { ...push(bed, part(progress, s.flight, s.bed), size, size * 0.1), pressed: 'bed' };
    if (progress < s.landing) return fly(bed, landing, path.riseOut, part(progress, s.bed, s.landing), size, 'tuck', 2);
    return stick(landing.x, landing.y, size, part(progress, s.landing, 1));
  },

  rest(progress) {
    const s = DMT_STAGES;
    if (progress < s.run) return progress;
    return [s.hurdle, s.flight, 1].reduce((best, stop) => (Math.abs(stop - progress) < Math.abs(best - progress) ? stop : best));
  },
};

// ---------------------------------------------------------------- trampoline: ten skills, always up and down on the cross
const ROUTINE = [
  ['layout', 0], ['pike', 1], ['tuck', -2], ['layout', -1], ['tuck', 2],
  ['pike', -1], ['tuck', 1], ['pike', -2], ['layout', 0], ['tuck', -2],
];
const TOUCH = 0.1;

export const trampoline = {
  at(progress, path, idle) {
    const { x, floor, size, rise, give } = path;
    const moment = clamp(progress) * ROUTINE.length;
    const index = Math.min(ROUTINE.length - 1, Math.floor(moment));
    const t = moment - index;
    const cross = { x, y: floor };
    if (t >= TOUCH && t <= 1 - TOUCH) {
      const [shape, turns] = ROUTINE[index];
      return fly(cross, cross, rise, part(t, TOUCH, 1 - TOUCH), size, shape, turns);
    }
    const contact = t > 0.5 ? part(t, 1 - TOUCH, 1) / 2 : 0.5 + part(t, 0, TOUCH) / 2;
    const jump = push(cross, contact, size, give);
    const calm = ease(idle);
    const pose = between(jump.pose, POSE.salute, calm);
    const press = jump.press * mix(1, 0.3, calm);
    return place(x, floor - standing(pose) * size + press * give, pose, { press });
  },

  rest: (progress) => Math.round(progress * ROUTINE.length) / ROUTINE.length,
};
