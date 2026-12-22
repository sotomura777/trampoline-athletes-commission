// The athlete on a card: a photo they own, printed in two colours, or the drawn figure of the site.
/* global athlete, POSES */
import { EXPORT_SCALE, HEIGHT, WIDTH, picture } from './kit.js';

const FIGURE_SCRIPT = '/assets/js/eras/draw.js';
const DARK = [10, 26, 128];
const LIGHT = [255, 255, 255];
const LONGEST_SIDE = 1600;
let figureScript = null;

// the animations of the page may have loaded the figure already, and it cannot be declared twice
function loadFigure() {
  if (typeof POSES !== 'undefined') return Promise.resolve();
  figureScript ||= new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = FIGURE_SCRIPT;
    script.onload = resolve;
    script.onerror = reject;
    document.head.append(script);
  });
  return figureScript;
}

const sitePhoto = (photo) => picture(photo.src);

// the licences ask for the name of the author on every copy; a photo sent by the athlete has no source page
export function creditOf({ credit }) {
  return credit.source ? `Photo: ${credit.author}, ${credit.licence}, edited` : '';
}

// The portrait of the site: a half body fills the width, a whole body shows from the head to the legs.
export async function sitePortrait(ctx, portrait) {
  const image = await sitePhoto(portrait);
  if (!image) return;
  const shape = portrait.width / portrait.height;
  const height = Math.min(640, Math.max(430, 345 / shape));
  const width = height * shape;
  ctx.drawImage(image, 206 - width / 2, 66, width, height);
}

// The flight photo of the site, with its shadow on the bed. A body that is straight upside down leans a little.
export async function siteFlight(ctx, flight) {
  const image = await sitePhoto(flight);
  if (!image) return;
  const shape = flight.width / flight.height;
  const height = Math.min(566 * flight.size, 215 / shape);
  const width = height * shape;
  ctx.save();
  const upright = shape < 0.5;
  ctx.translate(Math.min(244, 356 - width / 2), upright ? 297 : 345);
  if (upright) ctx.rotate(Math.PI / 20);
  ctx.shadowColor = 'rgba(15, 35, 160, .2)';
  ctx.shadowOffsetX = -48;
  ctx.shadowOffsetY = 60;
  ctx.drawImage(image, -width / 2, -height / 2, width, height);
  ctx.restore();
}

function sheet(width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(width);
  canvas.height = Math.round(height);
  return canvas;
}

// Every grey of the photo becomes a mix of the dark blue and white of the site. The photo never leaves the device.
export async function printPhoto(file) {
  const bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  const scale = Math.min(1, LONGEST_SIDE / Math.max(bitmap.width, bitmap.height));
  const canvas = sheet(bitmap.width * scale, bitmap.height * scale);
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const { data } = pixels;
  for (let index = 0; index < data.length; index += 4) {
    const grey = (data[index] * 0.299 + data[index + 1] * 0.587 + data[index + 2] * 0.114) / 255;
    const light = Math.min(1, Math.max(0, (grey - 0.08) * 1.16));
    for (let channel = 0; channel < 3; channel += 1) {
      data[index + channel] = DARK[channel] + (LIGHT[channel] - DARK[channel]) * light;
    }
  }
  ctx.putImageData(pixels, 0, 0);
  return canvas;
}

// Fills the box with the photo. frame = { zoom, x, y }, moved by the athlete.
export function coverPhoto(ctx, photo, box, frame) {
  const scale = Math.max(box.width / photo.width, box.height / photo.height) * frame.zoom;
  const width = photo.width * scale;
  const height = photo.height * scale;
  const spareX = width - box.width;
  const spareY = height - box.height;
  const left = box.x - spareX / 2 + Math.max(-spareX / 2, Math.min(spareX / 2, frame.x));
  const top = box.y - spareY / 2 + Math.max(-spareY / 2, Math.min(spareY / 2, frame.y));
  ctx.drawImage(photo, left, top, width, height);
}

// The photo on the blue stage, fading into it on every side.
export function photoOnStage(ctx, photo, box, frame) {
  const layer = sheet(WIDTH * EXPORT_SCALE, HEIGHT * EXPORT_SCALE);
  const own = layer.getContext('2d');
  own.scale(EXPORT_SCALE, EXPORT_SCALE);
  own.beginPath();
  own.rect(box.x, box.y, box.width, box.height);
  own.clip();
  coverPhoto(own, photo, box, frame);
  own.globalCompositeOperation = 'destination-in';
  const fade = own.createLinearGradient(0, box.y, 0, box.y + box.height);
  fade.addColorStop(0, 'rgba(0, 0, 0, .0)');
  fade.addColorStop(0.2, 'rgba(0, 0, 0, 1)');
  fade.addColorStop(0.72, 'rgba(0, 0, 0, 1)');
  fade.addColorStop(1, 'rgba(0, 0, 0, 0)');
  own.fillStyle = fade;
  own.fillRect(0, 0, WIDTH, HEIGHT);
  ctx.drawImage(layer, 0, 0, WIDTH, HEIGHT);
}

const POSE_IN_FLIGHT = { TRA: ['pike', 205], DMT: ['tuck', 215], TUM: ['straight', 200] };
const STANDING = { hip: 0, knee: 0, arm: 14, elbow: -10 };
const lookOf = (card) => ({ woman: card.gender === 'female', hair: card.gender === 'female' ? 'bun' : '', top: '#e60046' });

export async function standingFigure(ctx, card, x, y, size) {
  await loadFigure();
  athlete(ctx, x, y, size, 2, STANDING, lookOf(card));
}

export async function flyingFigure(ctx, card, discipline, x, y, size) {
  await loadFigure();
  const [pose, turn] = POSE_IN_FLIGHT[discipline];
  ctx.save();
  ctx.translate(-14, 18);
  athlete(ctx, x, y, size, turn, POSES[pose], lookOf(card), 'rgba(15, 35, 160, .2)');
  ctx.restore();
  athlete(ctx, x, y, size, turn, POSES[pose], lookOf(card));
}
