// The athletes of the last Games, one trampoline each: they jump, the Games end, and almost all of them come back.
import { clamp, ease, eras, mix, part, still } from '../anim/pen.js';
import { jumper } from './signs.js';
import { BED, TAB_BAR, narrow } from './tools.js';

const TILES = ['#bfe3ff', '#d6ecff', '#c9dcff', '#dff1ff'];
const EMPTY = '#eef0f6';
const GOLD = '#ffd27a';
const PERIOD = 1.8;

function area(W, H) {
  if (!narrow(W)) return { x: W * 0.5, y: 76, w: W * 0.5, h: H - 76, columns: 4 };
  const top = Math.max(H * 0.42, 300); // below the words
  return { x: 0, y: top, w: W, h: H - top - TAB_BAR, columns: 8 };
}

function tile(ctx, box, colour, here, time) {
  ctx.fillStyle = colour;
  ctx.fillRect(box.x, box.y, box.w + 1, box.h + 1);
  const size = Math.min(box.w * 0.46, box.h * 0.42);
  const [x, y] = [box.x + box.w / 2, box.y + box.h * 0.9];
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.w, box.h);
  ctx.clip();
  if (here >= 1) jumper(ctx, x, y, size, time, PERIOD);
  else {
    eras.bed(ctx, x, y, size * 1.9, { ...BED, fine: 18, depth: 0.26, leg: 0.14, dip: 0 });
    if (here > 0) { // the one who comes back falls from above onto the bed
      ctx.translate(0, -(1 - here) * box.h);
      jumper(ctx, x, y, size, PERIOD / 2, PERIOD);
    }
  }
  ctx.restore();
}

// how many athletes are jumping at this moment of the story
function present(q, { athletes, back, worlds }) {
  if (q < 1.6) return athletes * (1 - ease(part(q, 0.95, 1.45)));
  return worlds * ease(part(q, 1.9, 2.5)) + (back - worlds) * ease(part(q, 2.95, 3.3));
}

// the champions stay together; the others are spread, so the empty places are not all at the end
const CHAMPIONS = 2;
const placeOf = (k, athletes) => (k < CHAMPIONS ? k : CHAMPIONS + ((k - CHAMPIONS) * 11) % (athletes - CHAMPIONS));

export function comebackScene(numbers) {
  return (ctx, W, H, q, time) => {
    ctx.fillStyle = '#fffaf4';
    ctx.fillRect(0, 0, W, H);
    const { x, y, w, h, columns } = area(W, H);
    const rows = Math.ceil(numbers.athletes / columns);
    const [wide, tall] = [w / columns, h / rows];
    const count = present(q, numbers);
    const champions = ease(part(q, 3.9, 4.2));
    for (let k = 0; k < numbers.athletes; k += 1) {
      const place = placeOf(k, numbers.athletes);
      const [column, row] = [place % columns, Math.floor(place / columns)];
      const box = { x: x + column * wide, y: y + row * tall, w: wide, h: tall };
      const here = clamp(count - k);
      const colour = k < CHAMPIONS && champions > 0.5 ? GOLD : TILES[(column + row) % TILES.length];
      tile(ctx, box, here > 0 ? colour : EMPTY, here, still ? 0.7 : time + k * 0.37);
    }
  };
}

export function forLifeDoor(ctx, W, H, q, time) {
  ctx.fillStyle = '#ffe1a6';
  ctx.fillRect(0, 0, W, H);
  const phone = narrow(W);
  const places = phone ? [0.2, 0.5, 0.8] : [0.56, 0.72, 0.88];
  places.forEach((place, k) => {
    const size = (phone ? W * 0.2 : W * 0.115) * mix(0.75, 1.25, k / 2);
    jumper(ctx, W * place, H * (phone ? 0.82 : 0.8), size, still ? 0.7 : time + k * 0.6, PERIOD);
  });
}
