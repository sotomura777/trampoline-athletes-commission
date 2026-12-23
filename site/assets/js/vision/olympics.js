// The theme "olympics" (/vision/olympics): the places at the Games, who stays at home and the questions without an answer.
import { placesScene } from './places.js';
import { questionsScene } from './questions.js';
import { startScenes } from './stage.js';

const { games, quotas, finalists, absent } = document.querySelector('[data-scene="places"]').dataset;
const numbers = { games: JSON.parse(games), quotas: JSON.parse(quotas), finalists: Number(finalists), absent: Number(absent) };
startScenes({
  places: { draw: placesScene(numbers) },
  questions: { draw: questionsScene, lightWords: (q) => q < 4 },
});
