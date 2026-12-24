// What the scenes of the body in the air share: the gymnast, the bed and the colours.
import { INK, RED, eras } from '../../anim/pen.js';

export const BLUE = '#1f4fd8';
export const PAD = '#1d36c9';
export const TALL = 1.7; // metres: the gymnast of the drawings
export const BED_LOOK = { frame: INK, pad: PAD, under: '#8fb4e8', mesh: '#fff', spring: '#f5f8ff', mark: RED, fine: 40 };

export const look = (woman) => ({ woman, hair: woman ? 'bun' : '', top: woman ? BLUE : RED });

// a gymnast with the feet at this height of the canvas
export function stand(ctx, x, feet, size, pose, who) {
  eras.athlete(ctx, x, feet - size * 0.47, size, 0, pose, who);
}
