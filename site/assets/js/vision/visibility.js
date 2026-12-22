// The theme "visibility" (/vision/visibility): four drawings, each one explains a part of the idea.
import { airScene, jumpAgain } from './air.js';
import { lightScene } from './light.js';
import { startScenes } from './stage.js';
import { stripsScene } from './strips.js';
import { startWall, wallScene } from './wall.js';

startWall(document.querySelector('[data-scene="wall"]'), document.getElementById('vs-found'));
document.getElementById('vs-jump').addEventListener('click', jumpAgain);
startScenes({
  wall: { draw: wallScene },
  strips: { draw: stripsScene, lightWords: (beat) => beat >= 2.2 },
  air: { draw: airScene },
  light: { draw: lightScene, lightWords: (beat) => beat < 1.95 },
});
