// The small gymnast seen from the side, with two independent legs and arms.
// Angles in degrees: 0 = limb hanging down, positive = forward. Lengths are fractions of the height of the athlete.
import { eras, INK, PAPER, RED, RAD, mix } from './pen.js';

const THIGH = 0.25;
const SHIN = 0.24;
const SOLE = 0.03;
const SHADE = '#c0c4e2'; // the arm and the leg on the far side

// lean = trunk forward; toe = bend of the foot (0 pointed, 90 flat); grab 0..1 = hands holding the shins
export const POSE = {
  stand: { lean: 0, hipA: 3, kneeA: 0, hipB: -3, kneeB: 0, armA: 10, elbowA: 10, armB: -4, elbowB: 10, toe: 88, grab: 0 },
  salute: { lean: -3, hipA: 2, kneeA: 0, hipB: -2, kneeB: 0, armA: 164, elbowA: 0, armB: 150, elbowB: 0, toe: 88, grab: 0 },
  reach: { lean: 3, hipA: 3, kneeA: 0, hipB: 0, kneeB: 0, armA: 168, elbowA: 4, armB: 160, elbowB: 4, toe: 24, grab: 0 },
  gather: { lean: 4, hipA: 46, kneeA: 62, hipB: 16, kneeB: 44, armA: -34, elbowA: 14, armB: -44, elbowB: 14, toe: 40, grab: 0 },
  contact: { lean: -3, hipA: 14, kneeA: 14, hipB: 11, kneeB: 13, armA: 62, elbowA: 14, armB: 52, elbowB: 14, toe: 80, grab: 0 },
  load: { lean: 14, hipA: 38, kneeA: 54, hipB: 35, kneeB: 53, armA: 96, elbowA: 12, armB: 86, elbowB: 12, toe: 104, grab: 0 },
  tuck: { lean: 42, hipA: 104, kneeA: 142, hipB: 101, kneeB: 141, armA: 22, elbowA: 28, armB: 18, elbowB: 28, toe: 8, grab: 1 },
  pike: { lean: 48, hipA: 88, kneeA: 0, hipB: 85, kneeB: 0, armA: 60, elbowA: 4, armB: 56, elbowB: 4, toe: 8, grab: 1 },
  layout: { lean: 0, hipA: 0, kneeA: 0, hipB: -3, kneeB: 0, armA: 8, elbowA: 4, armB: 2, elbowB: 4, toe: 8, grab: 0 },
  arch: { lean: -16, hipA: -24, kneeA: 12, hipB: -28, kneeB: 14, armA: 176, elbowA: 0, armB: 168, elbowB: 0, toe: 10, grab: 0 },
  snap: { lean: 14, hipA: 32, kneeA: 6, hipB: 28, kneeB: 6, armA: 150, elbowA: 0, armB: 142, elbowB: 0, toe: 40, grab: 0 },
  split: { lean: 6, hipA: 38, kneeA: 0, hipB: -34, kneeB: 6, armA: 172, elbowA: 0, armB: 160, elbowB: 0, toe: 30, grab: 0 },
  absorb: { lean: 30, hipA: 62, kneeA: 82, hipB: 58, kneeB: 80, armA: 84, elbowA: 6, armB: 72, elbowB: 6, toe: 110, grab: 0 },
};

export const between = (from, to, t) => Object.fromEntries(Object.keys(from).map((key) => [key, mix(from[key], to[key], t)]));

// how far the hips are above the floor when the feet are on it
export function standing(pose) {
  const leg = (hip, knee) => Math.cos(hip * RAD) * THIGH + Math.cos((hip - knee) * RAD) * SHIN + SOLE;
  return Math.max(leg(pose.hipA, pose.kneeA), leg(pose.hipB, pose.kneeB));
}

// --- the run: the path of one foot around the hips, [moment of the stride, forward, above the floor]
const STRIDE = [
  [0, 0.2, 0.01], [0.16, -0.04, 0], [0.32, -0.28, 0.07], [0.44, -0.36, 0.23], [0.6, -0.14, 0.27],
  [0.76, 0.15, 0.25], [0.9, 0.29, 0.12], [1, 0.2, 0.01],
];
const RUN_HIPS = 0.47;
export const STRIDE_LENGTH = 1.5; // in heights of the athlete: the foot on the floor does not slide

function foot(moment) {
  const u = moment - Math.floor(moment);
  const next = STRIDE.findIndex((point) => point[0] > u);
  const [a, b] = [STRIDE[next - 1], STRIDE[next]];
  const t = (u - a[0]) / (b[0] - a[0]);
  return [mix(a[1], b[1], t), mix(a[2], b[2], t)];
}

function bend(forward, down) {
  const distance = Math.min(Math.hypot(forward, down), (THIGH + SHIN) * 0.995);
  const direction = Math.atan2(forward, down) / RAD;
  const top = Math.acos((THIGH ** 2 + distance ** 2 - SHIN ** 2) / (2 * THIGH * distance)) / RAD;
  const low = Math.acos((SHIN ** 2 + distance ** 2 - THIGH ** 2) / (2 * SHIN * distance)) / RAD;
  return [direction + top, top + low];
}

// strides = distance run divided by the length of a stride; effort 1 = leaning into the start, 0 = upright at full speed
export function running(strides, effort = 0) {
  const bounce = 0.018 * Math.cos((strides * 2 - 0.32) * 2 * Math.PI);
  const hips = RUN_HIPS - bounce;
  const [forwardA, upA] = foot(strides);
  const [forwardB, upB] = foot(strides + 0.5);
  const [hipA, kneeA] = bend(forwardA, hips - SOLE - upA);
  const [hipB, kneeB] = bend(forwardB, hips - SOLE - upB);
  const swing = Math.cos((strides - 0.02) * 2 * Math.PI) * 52;
  return {
    hips,
    pose: {
      lean: 8 + effort * 16, hipA, kneeA, hipB, kneeB,
      armA: -swing + 4, elbowA: 92 - swing * 0.35, armB: swing + 4, elbowB: 92 + swing * 0.35, toe: 74, grab: 0,
    },
  };
}

// the middle of the weight, measured from the hips of an athlete who is not turned: a salto turns around it
export function balance(pose) {
  const up = [Math.sin(pose.lean * RAD), -Math.cos(pose.lean * RAD)];
  const leg = (hip, knee) => [
    Math.sin(hip * RAD) * THIGH * 0.8 + Math.sin((hip - knee) * RAD) * SHIN * 0.25,
    Math.cos(hip * RAD) * THIGH * 0.8 + Math.cos((hip - knee) * RAD) * SHIN * 0.25,
  ];
  const [a, b] = [leg(pose.hipA, pose.kneeA), leg(pose.hipB, pose.kneeB)];
  return [0, 1].map((axis) => up[axis] * 0.2 * 0.62 + (a[axis] + b[axis]) * 0.19);
}

// where the hips are when the middle of the weight is at x, y
export function hipsFrom(x, y, size, pose, turn, face) {
  const [forward, down] = balance(pose);
  const own = turn * face * RAD;
  return [
    x - face * (forward * Math.cos(own) - down * Math.sin(own)) * size,
    y - (forward * Math.sin(own) + down * Math.cos(own)) * size,
  ];
}

// --- drawing, in the style of the athletes of the eras page
// x, y = hips; face -1 = looking to the left; turn = clockwise rotation of the whole body
export function drawGymnast(ctx, x, y, size, pose, { turn = 0, face = 1 } = {}) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(face, 1);
  const own = turn * face;
  // compass: 0 = up, 90 = forward
  const go = (from, compass, length) => [
    from[0] + Math.sin(compass * RAD) * length * size,
    from[1] - Math.cos(compass * RAD) * length * size,
  ];
  const outline = Math.max(1.1, size * 0.013);
  const shape = (points, fill, shade) => {
    const inside = points.map(([[px, py], radius]) => [px, py, radius * size]);
    eras.limb(ctx, inside.map(([px, py, radius]) => [px, py, radius + outline]), INK);
    eras.limb(ctx, inside, shade ? SHADE : fill);
  };
  const along = (from, to, t) => [mix(from[0], to[0], t), mix(from[1], to[1], t)];

  const trunk = pose.lean + own;
  const hip = [0, 0];
  const shoulder = go(hip, trunk, 0.285);
  const look = trunk + pose.grab * 22 - pose.lean * 0.3;
  const head = go(shoulder, look, 0.122);

  const legLine = (thigh, bent) => {
    const shin = 180 - thigh + bent + own;
    const knee = go(hip, 180 - thigh + own, THIGH);
    const ankle = go(knee, shin, SHIN);
    return { knee, ankle, toe: go(ankle, shin - pose.toe, 0.075) };
  };
  const leg = ({ knee, ankle, toe }, shade) => shape([
    [hip, 0.066], [along(hip, knee, 0.45), 0.056], [knee, 0.04], [along(knee, ankle, 0.3), 0.042], [ankle, 0.023], [toe, 0.016],
  ], PAPER, shade);
  const arm = (angle, bent, { knee, ankle }, shade) => {
    const loose = go(go(shoulder, 180 - angle + own, 0.16), 180 - angle - bent + own, 0.16);
    const hold = along(loose, along(knee, ankle, 0.5), pose.grab);
    const [elbow, hand] = eras.reach(shoulder, hold, 0.16 * size, 0.16 * size);
    shape([[shoulder, 0.038], [along(shoulder, elbow, 0.4), 0.034], [elbow, 0.025], [hand, 0.018]], PAPER, shade);
  };

  const near = legLine(pose.hipA, pose.kneeA);
  const far = legLine(pose.hipB, pose.kneeB);
  arm(pose.armB, pose.elbowB, far, true);
  leg(far, true);
  shape([[shoulder, 0.03], [head, 0.027]], PAPER);
  drawHead(ctx, head, look, size, shape, go);
  leg(near, false);
  shape([[hip, 0.068], [go(hip, trunk, 0.11), 0.056], [go(hip, trunk, 0.22), 0.071], [shoulder, 0.048]], RED);
  arm(pose.armA, pose.elbowA, near, false);
  ctx.restore();
}

function drawHead(ctx, head, look, size, shape, go) {
  shape([[go(head, look + 84, 0.05), 0.012], [go(head, look + 97, 0.062), 0.007]], PAPER); // nose
  shape([[head, 0.057], [go(head, look + 125, 0.03), 0.034]], PAPER);
  ctx.save();
  ctx.beginPath();
  ctx.arc(head[0], head[1], 0.063 * size, 0, 7);
  ctx.clip();
  const hair = [
    [go(head, look - 102, 0.05), 0.03], [go(head, look - 52, 0.05), 0.04],
    [go(head, look + 8, 0.055), 0.034], [go(head, look + 48, 0.066), 0.018],
  ];
  eras.limb(ctx, hair.map(([[px, py], radius]) => [px, py, radius * size]), INK);
  ctx.restore();
}
