// The theme "everyone" (/vision/everyone): the trampoline parks and the way from the park to the arena.
import { parksScene } from './parks.js';
import { pathScene } from './path.js';
import { startScenes } from './stage.js';

const { first, latest } = document.querySelector('[data-scene="parks"]').dataset;
startScenes({ parks: { draw: parksScene(Number(first), Number(latest)) }, path: { draw: pathScene } });
