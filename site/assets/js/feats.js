// The page /feats: the body in the air, told with comparisons, then the strongest feats, each with a drawing of its own,
// then the others one jump at a time, then the complete list.
import { drawBody } from './feats/body.js';
import { drawFeats } from './feats/drawn.js';
import { startJumps } from './feats/jump.js';
import { showList } from './feats/list.js';

const read = async (name) => (await fetch(`/data/${name}.json`)).json();
const [data, body] = await Promise.all([read('feats'), read('body_facts')]);
const byId = new Map(data.facts.map((fact) => [fact.id, fact]));
drawBody(document.getElementById('ft-body'), body);
drawFeats(document.getElementById('ft-drawn'), data.drawn, byId);
startJumps(document.getElementById('ft-jump'), data.jumps, byId);
showList(document.getElementById('ft-list'), data);
