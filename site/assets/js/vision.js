// The front page of the vision (/vision): the jump that tells it, and the door of each theme.
import { jumpScene, lightWords } from './vision/jump.js';
import { startScenes } from './vision/stage.js';
import { doorScene } from './vision/wall.js';

startScenes({ jump: { draw: jumpScene, lightWords }, 'door-visibility': { draw: doorScene } });
