// The front page of the vision (/vision): the jump that tells it, and the door of each theme.
import { forLifeDoor } from './vision/comeback.js';
import { storiesDoor } from './vision/crowd.js';
import { jumpScene, lightWords } from './vision/jump.js';
import { olympicsDoor } from './vision/questions.js';
import { everyoneDoor } from './vision/path.js';
import { startScenes } from './vision/stage.js';
import { perfectionDoor } from './vision/triples.js';
import { planDoor } from './vision/wheel.js';
import { doorScene } from './vision/wall.js';
import { allYearDoor } from './vision/year.js';

startScenes({
  jump: { draw: jumpScene, lightWords },
  'door-olympics': { draw: olympicsDoor },
  'door-plan': { draw: planDoor },
  'door-for-life': { draw: forLifeDoor },
  'door-visibility': { draw: doorScene },
  'door-perfection': { draw: perfectionDoor },
  'door-everyone': { draw: everyoneDoor },
  'door-stories': { draw: storiesDoor },
  'door-all-year': { draw: allYearDoor },
});
