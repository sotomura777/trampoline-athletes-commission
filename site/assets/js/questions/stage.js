// Two names for the same place, one question at a time, on the blue stage of the duels.
import { ask, element, tally } from './shared.js';

function sideNode(question, side) {
  const node = element('div', '', 'oq-side');
  const name = element('button', '', 'oq-name');
  name.type = 'button';
  name.setAttribute('aria-label', `It was ${side.answer}`);
  if (side.small) name.append(element('small', side.small));
  name.append(...side.big.map((line) => element('b', line)), element('span', 'This one'));
  const title = `${question.question} ${question.competition}`;
  name.addEventListener('click', () => ask({ id: question.id, title, answer: side.answer }));
  const source = element('a', side.says);
  source.href = side.source;
  source.target = '_blank';
  source.rel = 'noopener noreferrer';
  node.append(name, source);
  return node;
}

function turnButton(text, label, turn) {
  const node = element('button', text);
  node.type = 'button';
  node.setAttribute('aria-label', label);
  node.addEventListener('click', turn);
  return node;
}

function questionNode(question) {
  const node = element('div', '', 'oq-question');
  node.id = question.id;
  const head = element('header');
  head.append(element('p', `${question.competition} · ${question.event}`), element('h3', question.question));
  const sides = element('div', '', 'oq-sides');
  const [left, right] = question.sides.map((side) => sideNode(question, side));
  const or = element('i', '', 'oq-or');
  or.append(element('span', 'or'));
  sides.append(left, or, right);
  node.append(head, sides, tally(question.id));
  return node;
}

export function startStage(stage, questions) {
  let place = 0;
  const count = element('span');
  const turns = element('div', '', 'oq-turns');
  const move = (step) => {
    place = (place + step + questions.length) % questions.length;
    draw();
  };
  turns.append(turnButton('←', 'Previous question', () => move(-1)), count, turnButton('→', 'Next question', () => move(1)));
  const room = element('div');
  room.setAttribute('aria-live', 'polite');
  stage.append(room, turns);

  function draw() {
    room.replaceChildren(questionNode(questions[place]));
    count.textContent = `${place + 1} of ${questions.length}`;
  }

  function show(id) {
    const found = questions.findIndex((question) => question.id === id);
    if (found < 0) return;
    place = found;
    draw();
  }

  if (questions.length) draw();
  else stage.closest('section').hidden = true;
  return { show };
}
