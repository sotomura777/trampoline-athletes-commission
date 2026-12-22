// The first Worlds: two athletes at a time, one on the red trampoline and one on the blue, and a card for each judge.
import { INK, RED, Stage, eras, still } from '../anim/pen.js';
import { contactAt, drawJump } from './athlete.js';

const BLUE = '#1f4fd8';
const JUMP_SECONDS = 2.1;
const IN_THE_AIR = 0.42; // the moment shown to who asked for no movement
const BED = { frame: INK, under: '#8c8980', mesh: '#f4f2ea', mesh2: '#b9b6ac', web: 1, spring: INK, mark: '', leg: 0.15, depth: 0.22 };
const SIDES = [
  { x: 0.25, colour: RED, late: 0, shape: 'tuck', woman: true, hair: 'tail' },
  { x: 0.75, colour: BLUE, late: 0.5, shape: 'pike', woman: false, hair: '' },
];

export function startDuel(court) {
  let clock = 0;
  new Stage(court.querySelector('canvas'), (ctx, stage, seconds) => {
    clock += seconds;
    const width = Math.min(stage.width * 0.38, stage.height * 0.95);
    const front = stage.height - width * 0.19;
    const size = Math.min(width * 0.5, stage.height * 0.44);
    for (const { x, colour, late, shape, woman, hair } of SIDES) {
      const t = still ? IN_THE_AIR : (clock / JUMP_SECONDS + late) % 1;
      const contact = contactAt(t);
      eras.bed(ctx, stage.width * x, front, width, { ...BED, pad: colour, dip: contact });
      const floor = front - (width * BED.depth) / 2 + contact * width * 0.05;
      drawJump(ctx, { x: stage.width * x, floor, size, top: 1.04, t, shape, look: { woman, hair, top: colour } });
    }
    return !still;
  });
  court.querySelector('.ft-votes').addEventListener('click', (event) => {
    const card = event.target.closest('button');
    if (!card) return;
    card.dataset.vote = card.dataset.vote === 'red' ? 'blue' : 'red';
    card.setAttribute('aria-label', card.getAttribute('aria-label').replace(/:.*/, `: ${card.dataset.vote}`));
  });
}
