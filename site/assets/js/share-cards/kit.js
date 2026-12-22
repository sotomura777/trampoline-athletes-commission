// The pieces every card is made of: size, colours, lettering, flags and the symbol.
export const WIDTH = 360;
export const HEIGHT = 640;
export const EXPORT_SCALE = 3;
export const COLOURS = { blue: '#0f23a0', navy: '#000f3c', red: '#e60046', pink: '#ff4d7d', white: '#ffffff' };

const pictures = new Map();

export function picture(source) {
  if (!pictures.has(source)) {
    pictures.set(source, new Promise((resolve) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = () => resolve(null);
      image.src = source;
    }));
  }
  return pictures.get(source);
}

export const svgPicture = (markup) => picture(`data:image/svg+xml,${encodeURIComponent(markup)}`);

let flagsFile = null;

// some pages carry the drawings of the flags inside them, the others only have the file
function readFlags() {
  flagsFile ||= fetch('/assets/img/flags.svg')
    .then((answer) => answer.text())
    .then((text) => new DOMParser().parseFromString(text, 'image/svg+xml'))
    .catch(() => null);
  return flagsFile;
}

export async function flagPicture(country) {
  const symbol = document.getElementById(`fl-${country}`) || (await readFlags())?.getElementById(`fl-${country}`);
  if (!symbol) return null;
  const size = 'width="1026" height="684" viewBox="0 0 513 342"';
  const names = 'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"';
  return svgPicture(`<svg ${names} ${size}>${symbol.innerHTML}</svg>`);
}

export function loadFonts() {
  return Promise.all([
    document.fonts.load("italic 900 40px 'Barlow Condensed'"),
    document.fonts.load("italic 800 20px 'Barlow Condensed'"),
    document.fonts.load("600 13px 'Inter Tight'"),
    document.fonts.load("700 13px 'Inter Tight'"),
  ]);
}

const bigFont = (size) => `italic 900 ${size}px 'Barlow Condensed', sans-serif`;
const smallFont = (size, weight) => `${weight} ${size}px 'Inter Tight', sans-serif`;

// Large capitals. The size shrinks until the text fits. y is the baseline. Returns the size used.
export function bigText(ctx, text, x, y, { size, width = Infinity, colour = '#fff', align = 'left' }) {
  const capitals = text.toUpperCase();
  ctx.font = bigFont(size);
  const used = Math.min(size, size * (width / ctx.measureText(capitals).width));
  ctx.font = bigFont(used);
  ctx.fillStyle = colour;
  ctx.textAlign = align;
  ctx.fillText(capitals, x, y);
  return used;
}

// First name above the last name. The first name follows the last one when that one had to shrink.
export function nameText(ctx, card, x, y, { size, first, width, colour }) {
  const used = bigText(ctx, card.last, x, y, { size, width, colour });
  bigText(ctx, card.first, x, y - used * 0.72 - first * 0.24, { size: first, width });
}

function wrap(ctx, text, width) {
  const lines = [];
  for (const word of text.split(' ')) {
    const longer = lines.length ? `${lines[lines.length - 1]} ${word}` : word;
    if (lines.length && ctx.measureText(longer).width <= width) lines[lines.length - 1] = longer;
    else lines.push(word);
  }
  return lines;
}

// Running text, wrapped. Returns the baseline of the line after the last one.
export function smallText(ctx, text, x, y, options = {}) {
  const { size = 13, width = 316, colour = '#fff', align = 'left', weight = 600 } = options;
  ctx.font = smallFont(size, weight);
  ctx.fillStyle = colour;
  ctx.textAlign = align;
  const lines = wrap(ctx, text, width);
  lines.forEach((line, index) => ctx.fillText(line, x, y + index * size * 1.3));
  return y + lines.length * size * 1.3;
}

export function flag(ctx, image, x, y, width = 27) {
  if (!image) return 0;
  const height = width * (2 / 3);
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, 2);
  ctx.clip();
  ctx.drawImage(image, x, y, width, height);
  ctx.restore();
  ctx.strokeStyle = 'rgba(0, 15, 60, .18)';
  ctx.lineWidth = 0.7;
  ctx.strokeRect(x, y, width, height);
  return width + 8;
}

// The symbol with the name of the commission.
export async function brand(ctx, x, y, colour = '#fff') {
  const symbol = await picture(`/assets/logo/${colour === '#fff' ? 'symbol-white' : 'symbol'}.svg`);
  if (symbol) ctx.drawImage(symbol, x, y, 26, 26);
  ctx.font = "italic 800 14px 'Barlow Condensed', sans-serif";
  ctx.fillStyle = colour;
  ctx.textAlign = 'left';
  ctx.fillText('TRAMPOLINE', x + 34, y + 11.5);
  ctx.fillText("ATHLETES' COMMISSION", x + 34, y + 25);
}

// The address of the site at the bottom of every card, with the credit of the photo under it.
export function footer(ctx, note = '', height = HEIGHT) {
  const official = document.querySelector('link[rel="canonical"]')?.href || window.location.href;
  smallText(ctx, new URL(official).host, 22, height - 19, { size: 10.5, weight: 700 });
  if (note) smallText(ctx, note, 22, height - 7, { size: 8 });
}
