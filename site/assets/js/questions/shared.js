// What the parts of /questions share: how a question is asked, and how many people have answered it.
export function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

// question: { id, title, answer }. `answer` is the version the person chose, when there are two.
export const ask = (question) => dispatchEvent(new CustomEvent('tac:answer', { detail: question }));

const counts = fetch('/api/contributions/answers')
  .then((response) => (response.ok ? response.json() : { answers: {} }))
  .then(({ answers }) => new Map(Object.entries(answers)))
  .catch(() => new Map());

const inWords = (number) => (number === 1 ? '1 answer so far' : `${number} answers so far`);

async function write(node) {
  const number = (await counts).get(node.dataset.question) || 0;
  node.textContent = number ? inWords(number) : '';
}

// Empty until somebody answers: a row of zeros would say that nobody cares.
export function tally(id) {
  const node = element('p', '', 'oq-tally');
  node.dataset.question = id;
  write(node);
  return node;
}

addEventListener('tac:answered', async ({ detail: id }) => {
  const known = await counts;
  known.set(id, (known.get(id) || 0) + 1);
  document.querySelectorAll(`[data-question="${id}"]`).forEach(write);
});
