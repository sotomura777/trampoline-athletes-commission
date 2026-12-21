// The small gymnast seen from the side, with two independent legs and arms.
// Angles in degrees: 0 = limb hanging down, positive = forward. Lengths are fractions of the height of the athlete.
import { eras, INK, PAPER, RED, RAD, mix } from './pen.js';

const THIGH = 0.25;
const SHIN = 0.24;
const SOLE = 0.03;

export const POSE = {
  stand: { lean: 0, hipA: 3, kneeA: 0, hipB: -3, kneeB: 0, armA: 12, elbowA: 8, armB: -4, elbowB: 8 },
  salute: { lean: -3, hipA: 2, kneeA: 0, hipB: -2, kneeB: 0, armA: 166, elbowA: 0, armB: 152, elbowB: 0 },
  reach: { lean: 5, hipA: 5, kneeA: 4, hipB: 0, kneeB: 6, armA: 170, elbowA: 0, armB: 160, elbowB: 0 },
  load: { lean: 16, hipA: 44, kneeA: 58, hipB: 38, kneeB: 56, armA: 60, elbowA: 10, armB: 48, elbowB: 10 },
  tuck: { lean: 38, hipA: 128, kneeA: 135, hipB: 123, kneeB: 135, armA: 57, elbowA: -98, armB: 52, elbowB: -96 },
  pike: { lean: 46, hipA: 92, kneeA: 0, hipB: 88, kneeB: 0, armA: 74, elbowA: 0, armB: 68, elbowB: 0 },
  layout: { lean: -4, hipA: -6, kneeA: 0, hipB: -10, kneeB: 0, armA: 10, elbowA: 0, armB: 2, elbowB: 0 },
  arch: { lean: -16, hipA: -26, kneeA: 14, hipB: -32, kneeB: 18, armA: 176, elbowA: 0, armB: 168, elbowB: 0 },
  snap: { lean: 14, hipA: 34, kneeA: 6, hipB: 30, kneeB: 6, armA: 150, elbowA: 0, armB: 142, elbowB: 0 },
  split: { lean: 6, hipA: 38, kneeA: 0, hipB: -34, kneeB: 6, armA: 172, elbowA: 0, armB: 160, elbowB: 0 },
  absorb: { lean: 28, hipA: 66, kneeA: 82, hipB: 60, kneeB: 80, armA: 84, elbowA: 0, armB: 72, elbowB: 0 },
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
      armA: -swing + 4, elbowA: 92 - swing * 0.35, armB: swing + 4, elbowB: 92 + swing * 0.35,
    },
  };
}

// --- drawing. x, y = hips; face -1 = looking to the left; turn = clockwise rotation of the whole body
export function drawGymnast(ctx, x, y, size, pose, { turn = 0, face = 1 } = {}) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(face, 1);
  const own = turn * face;
  const at = (angle, from, length) => [
    from[0] + Math.sin((angle - own) * RAD) * length * size,
    from[1] + Math.cos((angle - own) * RAD) * length * size,
  ];
  const outline = Math.max(1.3, size * 0.014);
  const shape = (points, fill, shade) => {
    eras.limb(ctx, points.map(([px, py, r]) => [px, py, r * size + outline]), INK);
    const inside = points.map(([px, py, r]) => [px, py, r * size]);
    eras.limb(ctx, inside, fill);
    if (shade) eras.limb(ctx, inside, 'rgba(15,35,160,.26)');
  };

  const hip = [0, 0];
  const up = 180 - pose.lean;
  const chest = at(up, hip, 0.2);
  const shoulder = at(up, hip, 0.285);
  const head = at(up - pose.lean * 0.15, shoulder, 0.128);
  const leg = (angle, knee, shade) => {
    const joint = at(angle, hip, THIGH);
    const calf = at(angle - knee, joint, SHIN * 0.32);
    const ankle = at(angle - knee, joint, SHIN);
    const toe = at(angle - knee + 58, ankle, 0.075);
    shape([[...hip, 0.064], [...at(angle, hip, THIGH * 0.5), 0.056], [...joint, 0.039]], PAPER, shade);
    shape([[...joint, 0.038], [...calf, 0.042], [...ankle, 0.022], [...toe, 0.017]], PAPER, shade);
  };
  const arm = (angle, elbow, shade) => {
    const joint = at(angle, shoulder, 0.155);
    const hand = at(angle + elbow, joint, 0.165);
    shape([[...shoulder, 0.036], [...joint, 0.026], [...hand, 0.02]], PAPER, shade);
  };

  arm(pose.armB, pose.elbowB, true);
  leg(pose.hipB, pose.kneeB, true);
  shape([[...shoulder, 0.028], [...head, 0.028]], PAPER);
  shape([[...head, 0.06]], PAPER);
  ctx.fillStyle = INK;
  ctx.beginPath();
  ctx.arc(...head, 0.066 * size, (150 + own) * RAD, (322 + own) * RAD);
  ctx.fill();
  leg(pose.hipA, pose.kneeA, false);
  shape([[...hip, 0.066], [...at(up, hip, 0.1), 0.056], [...chest, 0.068], [...shoulder, 0.05]], RED);
  arm(pose.armA, pose.elbowA, false);
  ctx.restore();
}
