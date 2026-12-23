// The front page of the vision (/vision): the jump that tells it, and the door of each theme.
import { forLifeDoor } from './vision/comeback.js';
import { jumpScene, lightWords } from './vision/jump.js';
import { everyoneDoor } from './vision/path.js';
import { startScenes } from './vision/stage.js';
import { perfectionDoor } from './vision/triples.js';
import { doorScene } from './vision/wall.js';

startScenes({
  jump: { draw: jumpScene, lightWords },
  'door-for-life': { draw: forLifeDoor },
  'door-visibility': { draw: doorScene },
  'door-perfection': { draw: perfectionDoor },
  'door-everyone': { draw: everyoneDoor },
});
