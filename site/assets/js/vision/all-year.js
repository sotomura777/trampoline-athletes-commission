// The theme "all-year" (/vision/all-year): the weeks of a season, what holds the sport up and the great cities.
import { cityScene } from './city.js';
import { pillarsScene } from './pillars.js';
import { startScenes } from './stage.js';
import { yearScene } from './year.js';

const { weeks } = document.querySelector('[data-scene="year"]').dataset;
startScenes({
  year: { draw: yearScene(JSON.parse(weeks)) },
  pillars: { draw: pillarsScene },
  city: { draw: cityScene, lightWords: (q) => q >= 1 },
});
