// The boards of /leaders: the five best marks of the season in each part of the score. Reads /data/leaders.json, already in order.
import { flagIcon, make } from './preview/parts.js';
import { choose, once, showScopes, withScope } from './world/scope.js';

const MARKS = {
  total: ['Total score', 'Best single routine', ''],
  difficulty: ['Difficulty', 'Highest difficulty in one routine', ''],
  execution: ['Execution', 'Best execution in one routine', ''],
  time_of_flight: ['Time of flight', 'Longest time of flight in one routine', ' s'],
  synchronisation: ['Synchronisation', 'Best synchronisation in one routine', ''],
  horizontal_displacement: ['Horizontal displacement', 'Best horizontal displacement score', ''],
};
const DECIMALS = {
  TRA: { total: 2, time_of_flight: 2 },
  SYN: { total: 2, execution: 2, synchronisation: 2, horizontal_displacement: 2 },
};
const COIL = '<svg aria-hidden="true"><use href="#coil-bar" width="100%" height="100%"/></svg>';
const page = document.getElementById('v-ld');
const place = document.getElementById('ldbody');
const load = once('/data/leaders.json');

function named(tag, className, html) {
  const node = make(tag, className);
  node.innerHTML = html;
  return node;
}

function nameOf(athlete) {
  if (!athlete.wg_id) return make('span', 'hm-n', athlete.name);
  const link = make('a', 'hm-n ld-name', athlete.name);
  link.href = `/athlete?id=${athlete.wg_id}`;
  return link;
}

function whoOf(line) {
  const names = line.athletes.flatMap((athlete, index) => (index ? [' & ', nameOf(athlete)] : [nameOf(athlete)]));
  const country = make('small', '', flagIcon(line.country), line.country);
  return [make('i', 'rk', String(line.place)), make('span', 'ld-who', ...names), ' ', country];
}

const whereOf = (line) => make('span', 'ld-at', [line.event, line.city].filter(Boolean).join(' · '));

// a spring for the trampolines, the red track for tumbling
function spring(line, value, unit) {
  const bar = make('span', 'sline', make('i', 'spad'), named('span', 'sp', COIL), make('i', 'knob'),
    make('em', '', value, make('small', '', unit)));
  const row = make('div', line.place === 1 ? 'spo win' : 'spo', make('span', 'sl', ...whoOf(line)), whereOf(line), bar);
  row.style.setProperty('--p', `${line.bar}%`);
  return row;
}

function track(line, value) {
  const row = make('div', line.place === 1 ? 'lane win' : 'lane', make('i', 'fill'), make('span', 'lb', ...whoOf(line)),
    make('em', '', make('b', '', value)));
  row.style.setProperty('--n', line.bar);
  return make('div', 'ld-lane', row, whereOf(line));
}

function board(one, discipline, gender, season) {
  const [title, words, unit] = MARKS[one.mark];
  const decimals = (DECIMALS[discipline] || {})[one.mark] || 1;
  const draw = discipline === 'TUM' ? track : spring;
  const what = ['DMT', 'TUM'].includes(discipline) ? words.replace('routine', 'pass') : words;
  const last = one.lines[one.lines.length - 1].value.toFixed(decimals);
  return make('article', 'poll voted lead',
    make('div', 'phd', make('span', `tg ${discipline.toLowerCase()}`, discipline), make('span', 'stt', `${gender} · ${season}`)),
    make('h3', '', title), make('div', 'psub', what),
    make('div', 'opts', ...one.lines.map((line) => draw(line, line.value.toFixed(decimals), unit))),
    one.tied ? make('div', 'tie', `+${one.tied} more tied on ${last}`) : null);
}

if (page) {
  const chosen = { discipline: 'TRA', gender: 'Women' };
  const disciplines = [...page.querySelectorAll('[data-ldd]')];
  const genders = [...page.querySelectorAll('[data-ldg]')];
  let state = null;
  const draw = async () => {
    const data = await load();
    showScopes(page, Object.keys(data.competitions));
    const own = data.competitions[state.scope][chosen.discipline];
    if (!own[chosen.gender]) chosen.gender = 'Women';
    genders.forEach((button) => { button.hidden = !own[button.dataset.ldg]; });
    choose(genders, genders.find((button) => button.dataset.ldg === chosen.gender));
    choose(disciplines, disciplines.find((button) => button.dataset.ldd === chosen.discipline));
    const boards = own[chosen.gender].map((one) => board(one, chosen.discipline, chosen.gender, data.season));
    place.replaceChildren(make('div', 'pgrid', ...boards));
  };
  disciplines.forEach((button) => button.addEventListener('click', () => {
    chosen.discipline = button.dataset.ldd;
    draw();
  }));
  genders.forEach((button) => button.addEventListener('click', () => {
    chosen.gender = button.dataset.ldg;
    draw();
  }));
  state = withScope(page, draw);
}
