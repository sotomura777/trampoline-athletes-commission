// The equipment behind each card, seen from above. Each discipline has only its own:
// woven bed, springs and pads for trampoline and double mini, the red track for tumbling.
import { HEIGHT, WIDTH, svgPicture } from './kit.js';

const page = (height, content) => `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH * 3}" height="${height * 3}"
  viewBox="0 0 ${WIDTH} ${height}">${content}</svg>`;

const DARK_THREADS = [
  [0, 0.6, 7, 5.8, '#0d1330'], [0.6, 0, 5.8, 7, '#161e44'], [2, 0.6, 1.4, 5.8, '#2a3566'],
  [7.6, 0, 5.8, 7, '#0d1330'], [7, 0.6, 7, 5.8, '#161e44'], [7, 2, 7, 1.4, '#2a3566'],
  [0.6, 7, 5.8, 7, '#0d1330'], [0, 7.6, 7, 5.8, '#161e44'], [0, 9, 7, 1.4, '#2a3566'],
  [7, 7.6, 7, 5.8, '#0d1330'], [7.6, 7, 5.8, 7, '#161e44'], [9, 7.6, 1.4, 5.8, '#2a3566'],
];

function darkMesh(id, scale) {
  const weave = DARK_THREADS
    .map(([x, y, w, h, colour]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${colour}"/>`)
    .join('');
  return `<pattern id="${id}" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="scale(${scale})">
    <rect width="14" height="14" fill="#4a5a92"/>${weave}</pattern>`;
}

function whiteMesh(id, scale) {
  return `<pattern id="${id}" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="scale(${scale})">
    <rect width="12" height="12" fill="#c3d0ee"/>
    <path d="M0 3.4H12M0 9.4H12" stroke="#9fb0d6" stroke-width="2.9" opacity=".55"/>
    <path d="M0 3H12M0 9H12" stroke="#fff" stroke-width="2.5"/>
    <path d="M3.4 0V12M9.4 0V12" stroke="#9fb0d6" stroke-width="2.9" opacity=".45"/>
    <path d="M3 0V12M9 0V12" stroke="#fff" stroke-width="2.5"/>
    <path d="M1.6 4l1.8-2M7.6 4l1.8-2M1.6 10l1.8-2M7.6 10l1.8-2" stroke="#cfd9ef" stroke-width=".8"/></pattern>`;
}

const BLUE_VEIL = `<linearGradient id="veil" x2="0" y2="1"><stop offset="0" stop-color="#0f23a0" stop-opacity=".97"/>
  <stop offset=".5" stop-color="#1531c4" stop-opacity=".66"/><stop offset="1" stop-color="#0f23a0" stop-opacity=".9"/></linearGradient>`;
const CARPET = `<pattern id="carpet" width="5" height="5" patternUnits="userSpaceOnUse">
  <path d="M0 1.2H2.5M2.5 3.7H5" stroke="#fff" stroke-width=".7" opacity=".09"/></pattern>`;
const TRACK = `<linearGradient id="track" x2="1"><stop offset="0" stop-color="#b50f2c"/><stop offset=".08" stop-color="#e02341"/>
  <stop offset=".92" stop-color="#d81e3a"/><stop offset="1" stop-color="#a30d27"/></linearGradient>`;
const all = (fill) => `<rect width="${WIDTH}" height="${HEIGHT}" fill="${fill}"/>`;

// the red track from above, with its white line in the middle
function track(x, width) {
  const middle = x + width / 2;
  return `<rect x="${x}" width="${width}" height="${HEIGHT}" fill="url(#track)"/>
    <rect x="${x}" width="${width}" height="${HEIGHT}" fill="url(#carpet)"/>
    <rect x="${middle - 4}" width="8" height="${HEIGHT}" fill="#fff"/>`;
}

// behind the athlete in flight: the open white bed
const FLIGHT = {
  TRA: `<defs>${whiteMesh('mesh', 0.8)}</defs>${all('url(#mesh)')}<g stroke="#dc1638" fill="none">
    <rect x="136" y="60" width="300" height="430" stroke-width="6"/><path d="M296 222V318M248 270H360" stroke-width="8"/></g>`,
  DMT: `<defs>${whiteMesh('mesh', 0.8)}</defs>${all('url(#mesh)')}<g stroke="#dc1638" fill="none">
    <path d="M136 0V522M136 130H360M136 390H360" stroke-width="6"/></g>`,
  TUM: `<defs>${TRACK}${CARPET}</defs>${all('#dbe5fa')}
    <path d="M128 0V${HEIGHT}" stroke="#1f3fd8" stroke-width="5"/>${track(150, 210)}`,
};

// behind the number: the marks of the equipment, from `top` to `bottom`
const NUMBER = {
  TRA: (top, bottom) => `<defs>${darkMesh('mesh', 1.35)}${BLUE_VEIL}</defs>
    ${all('url(#mesh)')}${all('url(#veil)')}<g stroke="#e60046" fill="none">
    <rect x="26" y="${top}" width="420" height="${bottom - top}" stroke-width="7"/>
    <path d="M0 ${(top + bottom) / 2}H26M236 0V${top}" stroke-width="2.5" opacity=".7"/></g>`,
  DMT: (top, bottom) => `<defs>${darkMesh('mesh', 1.35)}${BLUE_VEIL}</defs>
    ${all('url(#mesh)')}${all('url(#veil)')}<g stroke="#e60046" fill="none">
    <path d="M360 ${top + 4}H26V${bottom}H360" stroke-width="7"/></g>`,
  TUM: (top, bottom) => `<defs>${TRACK}${CARPET}</defs>${all('#1430b8')}${all('url(#carpet)')}
    <rect y="${top + 4}" width="360" height="${bottom - top - 4}" fill="#d81e3a"/>
    <rect y="${top + 4}" width="360" height="${bottom - top - 4}" fill="url(#carpet)"/>
    <path d="M0 ${top + 7}H360M0 ${bottom - 3}H360" stroke="#8f0f24" stroke-width="6"/>
    <path d="M0 ${bottom - 14}H360" stroke="#fff" stroke-width="7"/>`,
};

function spring(x) {
  return `<ellipse cx="${x}" cy="17" rx="5" ry="3.8" fill="none" stroke="url(#steel)" stroke-width="2"/>
    <rect x="${x - 6}" y="20" width="12" height="44" rx="4" fill="url(#steel)"/>
    <rect x="${x - 6}" y="20" width="12" height="44" rx="4" fill="url(#coil)"/>`;
}

const PAD = `<linearGradient id="pad" x2="0" y2="1"><stop offset="0" stop-color="#3a5cf0"/><stop offset=".2" stop-color="#1f3fd8"/>
  <stop offset="1" stop-color="#1a36c4"/></linearGradient>`;
const SPRINGS = `<defs>${PAD}
  <linearGradient id="steel"><stop offset="0" stop-color="#5b6170"/><stop offset=".3" stop-color="#e9edf5"/>
    <stop offset=".5" stop-color="#fff"/><stop offset=".75" stop-color="#9aa1b2"/><stop offset="1" stop-color="#4a4f5c"/></linearGradient>
  <pattern id="coil" width="14" height="3.2" patternUnits="userSpaceOnUse">
    <path d="M-1 .4L15 2.4" stroke="#3a3f4b" stroke-width="1" opacity=".75"/></pattern></defs>
  <rect width="360" height="14" fill="#070b1e"/><path d="M0 4H360M0 10.5H360" stroke="#3b4675" stroke-dasharray="4 3"/>
  <rect y="14" width="360" height="50" fill="#141a36"/>
  ${Array.from({ length: 12 }, (_, index) => spring(15 + index * 30)).join('')}
  <rect y="60" width="360" height="36" fill="url(#pad)"/>`;
const TRACK_STRIP = `<defs>${PAD}${CARPET}</defs><rect width="360" height="96" fill="#d81e3a"/>
  <rect width="360" height="96" fill="url(#carpet)"/><path d="M0 2.5H360" stroke="#8f0f24" stroke-width="5"/>
  <path d="M0 33H360" stroke="#fff" stroke-width="7"/><path d="M0 62H360" stroke="#8f0f24" stroke-width="5"/>
  <rect y="64" width="360" height="32" fill="url(#pad)"/>`;

export const STRIP_HEIGHT = 96;

export async function drawBackground(ctx, kind, discipline, [top, bottom] = [96, 426]) {
  const drawing = kind === 'flight' ? FLIGHT[discipline] : NUMBER[discipline](top, bottom);
  ctx.drawImage(await svgPicture(page(HEIGHT, drawing)), 0, 0, WIDTH, HEIGHT);
}

// the edge of the equipment along the bottom of a card
export async function drawStrip(ctx, discipline, height = HEIGHT) {
  const image = await svgPicture(page(STRIP_HEIGHT, discipline === 'TUM' ? TRACK_STRIP : SPRINGS));
  ctx.drawImage(image, 0, height - STRIP_HEIGHT, WIDTH, STRIP_HEIGHT);
}

// the blue stage of the select screen
export function drawStage(ctx, x, y) {
  const light = ctx.createRadialGradient(x, y, 0, x, y, 430);
  light.addColorStop(0, '#3558ee');
  light.addColorStop(0.48, '#1430b8');
  light.addColorStop(1, '#0a1a80');
  ctx.fillStyle = light;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

export function drawShaft(ctx) {
  const light = ctx.createLinearGradient(110, 0, 360, 120);
  light.addColorStop(0, 'rgba(255, 255, 255, .13)');
  light.addColorStop(1, 'rgba(255, 255, 255, .02)');
  ctx.fillStyle = light;
  ctx.beginPath();
  ctx.moveTo(190, 0);
  ctx.lineTo(360, 0);
  ctx.lineTo(360, 300);
  ctx.lineTo(270, HEIGHT);
  ctx.lineTo(20, HEIGHT);
  ctx.fill();
}
