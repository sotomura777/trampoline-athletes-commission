// The page /questions: the doubts of the data that the community can solve. Every answer opens the window of contribute.js.
import { startStage } from './questions/stage.js';
import { showSheets } from './questions/sheets.js';
import { ask, element, tally } from './questions/shared.js';

const data = await (await fetch('/data/open_questions.json')).json();

function gapNode(gap) {
  const node = element('li');
  node.id = gap.id;
  const words = element('div');
  words.append(element('h3', gap.question), element('p', gap.text), tally(gap.id));
  const button = element('button', 'I can help', 'btn navy');
  button.type = 'button';
  button.addEventListener('click', () => ask({ id: gap.id, title: gap.question }));
  node.append(words, button);
  return node;
}

function solvedNode(one) {
  const node = element('li');
  const words = element('div');
  words.append(element('h3', one.question), element('p', one.answer));
  if (one.thanks) words.append(element('p', `Thank you, ${one.thanks}.`, 'oq-thanks'));
  node.append(words);
  return node;
}

const stage = startStage(document.getElementById('oq-stage'), data.two_names);
const sheets = showSheets(data);
document.getElementById('oq-gaps').append(...data.gaps.map(gapNode));
if (data.solved.length) {
  const solved = document.getElementById('oq-solved');
  solved.hidden = false;
  solved.querySelector('ul').append(...data.solved.map(solvedNode));
}

// /questions?q=<id> goes straight to one question: for a post or a message to somebody who may know
const wanted = new URLSearchParams(location.search).get('q');
if (wanted) {
  stage.show(wanted);
  sheets.show(wanted);
  document.getElementById(wanted)?.scrollIntoView({ block: 'center' });
}
