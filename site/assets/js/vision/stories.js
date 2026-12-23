// The theme "stories" (/vision/stories): the people who follow a hero, and a competition told before, during and after.
import { crowdScene } from './crowd.js';
import { showScene } from './show.js';
import { startScenes } from './stage.js';
import { toldScene } from './told.js';

const { fans } = document.querySelector('[data-scene="crowd"]').dataset;
startScenes({
  crowd: { draw: crowdScene(Number(fans)), lightWords: () => true },
  told: { draw: toldScene },
  show: { draw: showScene, lightWords: (q) => q >= 1 },
});
