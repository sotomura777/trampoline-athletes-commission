// Shared by every drawing of the vision pages: colours, sizes, where the feet are, the print of a photo.
import { RAD, RED, clamp, ease, eras, mix, part } from '../anim/pen.js';

const { athlete, POSES, blend } = eras;
export const NIGHT = '#0a0f3c';
export const BED = {
  pad: '#1f3fd0', under: '#cfdcf8', mesh: '#ffffff', spring: '#8d97b5', frame: '#5b6684', mark: RED, fine: 44, depth: 0.24, leg: 0.6,
};
export const LOOK = { top: RED };
export const narrow = (W) => W < 760;
export const TAB_BAR = 92; // what the menu at the bottom of a phone covers

const rgb = (hex) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16));
export function colourAt(stops, place) {
  const k = clamp(Math.floor(place), 0, stops.length - 2);
  const [a, b] = [rgb(stops[k]), rgb(stops[k + 1])];
  const t = clamp(place - k);
  return `rgb(${a.map((v, i) => Math.round(mix(v, b[i], t))).join()})`;
}

// from the middle of the body, as athlete() measures it, to the point of the feet of somebody upright
export function feetBelow(pose, size) {
  const fold = Math.min(1, pose.hip / 130);
  const down = (angle, length) => -Math.cos(angle * RAD) * length;
  const thigh = 180 - pose.hip;
  const shin = thigh + pose.knee;
  const middle = mix(-0.285 * 0.35, down(thigh, 0.12), 0.35 * fold);
  return (down(thigh, 0.25) + down(shin, 0.235) + down(shin - 8, 0.085) - middle) * size;
}

// somebody with the feet on the bed; press 0..1 bends the knees a little
export function standOn(ctx, x, y, size, press, look = LOOK) {
  const pose = blend(POSES.up, POSES.crouch, press * 0.35);
  athlete(ctx, x, y - feetBelow(pose, size), size, 0, pose, look);
}

// one salto from the bed to the bed. t 0..1; returns the turn and the pose
export function salto(t, turns, trick) {
  const closed = ease(part(t, 0.08, 0.3)) * (1 - ease(part(t, 0.66, 0.88)));
  return { turn: 360 * turns * ease(part(t, 0.06, 0.92)), pose: blend(POSES.up, POSES[trick], closed) };
}

const photos = {};
for (const name of ['flight', 'portrait']) {
  photos[name] = new Image();
  photos[name].src = `/assets/img/eras/${name}.webp`;
}
const shades = {};
function shadeOf(name, colour) {
  const key = name + colour;
  if (!shades[key]) {
    const image = photos[name];
    const copy = document.createElement('canvas');
    copy.width = image.width;
    copy.height = image.height;
    const c = copy.getContext('2d');
    c.drawImage(image, 0, 0);
    c.globalCompositeOperation = 'source-in';
    c.fillStyle = colour;
    c.fillRect(0, 0, copy.width, copy.height);
    shades[key] = copy;
  }
  return shades[key];
}
// the photo as a two-colour print, with its shadow moved to one side
export function print(ctx, name, x, y, height, colour, turn = 0) {
  const image = photos[name];
  if (!image.complete || !image.width) return;
  const width = (height * image.width) / image.height;
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(turn * RAD);
  ctx.drawImage(shadeOf(name, colour), -width / 2 - height * 0.028, -height / 2 + height * 0.012, width, height);
  ctx.drawImage(image, -width / 2, -height / 2, width, height);
  ctx.restore();
}
