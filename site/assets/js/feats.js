// The page /feats: the strongest feats, each with a drawing of its own, then the others one jump at a time, then the complete list.
import { drawFeats } from './feats/drawn.js';
import { startJumps } from './feats/jump.js';
import { showList } from './feats/list.js';

const data = await (await fetch('/data/feats.json')).json();
const byId = new Map(data.facts.map((fact) => [fact.id, fact]));
drawFeats(document.getElementById('ft-drawn'), data.drawn, byId);
startJumps(document.getElementById('ft-jump'), data.jumps, byId);
showList(document.getElementById('ft-list'), data);
