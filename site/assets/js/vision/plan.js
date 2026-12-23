// The theme "plan" (/vision/plan): the wheel that never leaves its place, the way to a goal and what a plan is made of.
import { roadScene } from './road.js';
import { startScenes } from './stage.js';
import { wheelScene } from './wheel.js';

startScenes({
  wheel: { draw: wheelScene },
  road: { draw: roadScene, lightWords: (q) => q >= 1 && q < 2 },
});
