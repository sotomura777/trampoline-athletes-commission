// The timeline of /rules: what changed in one discipline, period by period, the newest first. Reads /data/rule_changes.json, already in
// order. Each change is one easy sentence; the technical detail, the reason and the sources open under it.
import { make } from './preview/parts.js';
import { once } from './world/scope.js';

const page = document.getElementById('v-rl');
const place = document.getElementById('rlbody');
const load = once('/data/rule_changes.json');
const chosen = { discipline: 'TRA', kind: 'all' };

function sourceLink({ name, url }) {
  if (!url) return make('span', '', name);
  const link = make('a', '', name);
  link.href = url;
  link.target = '_blank';
  link.rel = 'noopener';
  return link;
}

const separated = (nodes) => nodes.flatMap((node, index) => (index ? [' · ', node] : [node]));

function note(title, text, sources = []) {
  const links = sources.length ? make('small', '', ...separated(sources.map(sourceLink))) : null;
  return make('p', 'rl-note', make('b', '', title), text, links && ' ', links);
}

function technical(change) {
  return make('details', 'rl-detail', make('summary', '', 'Technical detail'),
    make('p', '', change.detail),
    change.reading ? note('Reading the results', change.reading) : null,
    change.why ? note('Why?', change.why.text, change.why.sources) : null,
    make('p', 'rl-source', `${change.checked}. Source: `, ...separated(change.sources.map(sourceLink))));
}

function row(change, kinds) {
  return make('li', 'rl-row', make('span', 'rl-year', change.years),
    make('div', 'rl-text', make('span', 'rl-kind', kinds[change.kind]), make('h4', '', change.easy), technical(change)));
}

function period({ title, changes }, isFirst, kinds) {
  const count = `${changes.length} ${changes.length === 1 ? 'change' : 'changes'}`;
  const block = make('details', 'rl-period', make('summary', '', make('h3', '', title), make('span', '', count)),
    make('ol', '', ...changes.map((change) => row(change, kinds))));
  block.open = isFirst;
  return block;
}

async function draw() {
  const { kinds, changes, disciplines } = await load();
  const wanted = (change) => chosen.kind === 'all' || change.kind === chosen.kind;
  const periods = disciplines[chosen.discipline]
    .map(({ title, changes: places }) => ({ title, changes: places.map((one) => changes[one]).filter(wanted) }))
    .filter((one) => one.changes.length);
  place.replaceChildren(...periods.map((one, index) => period(one, index === 0, kinds)));
}

function listen(selector, key) {
  const buttons = [...page.querySelectorAll(selector)];
  const mark = () => buttons.forEach((button) => {
    const isOn = button.dataset[key] === chosen[key];
    button.classList.toggle('on', isOn);
    button.setAttribute('aria-pressed', String(isOn));
  });
  buttons.forEach((button) => button.addEventListener('click', () => {
    chosen[key] = button.dataset[key];
    mark();
    draw();
  }));
  mark();
}

if (page && place) {
  listen('[data-discipline]', 'discipline');
  listen('[data-kind]', 'kind');
  const start = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    start.disconnect();
    draw();
  });
  start.observe(page);
}
