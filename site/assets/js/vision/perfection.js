// The theme "perfection" (/vision/perfection): the rules that change, the ten triples and the sport that has to be shown.
import { changesScene } from './changes.js';
import { marksScene } from './marks.js';
import { shownScene } from './shown.js';
import { startScenes } from './stage.js';
import { triplesScene } from './triples.js';

const dataOf = (name) => document.querySelector(`[data-scene="${name}"]`).dataset;
startScenes({
  changes: { draw: changesScene(JSON.parse(dataOf('changes').changes)) },
  triples: { draw: triplesScene(JSON.parse(dataOf('triples').steps)) },
  marks: { draw: marksScene },
  shown: { draw: shownScene, lightWords: () => true },
});
