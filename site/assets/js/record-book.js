// The table of /records: the best marks of each year, in every major competition or in one kind.
// Reads /data/record_book.json, where the best arrive already chosen.
import { flagIcon, make } from './preview/parts.js';
import { choose, once, withScope } from './world/scope.js';

const MARKS = [['total', 'Total score', 2, ''], ['difficulty', 'Difficulty', 1, ''], ['execution', 'Execution', 1, ''],
  ['time_of_flight', 'Time of flight', 2, ' s'], ['horizontal_displacement', 'Horizontal displacement', 1, '']];
const GENDERS = { W: 'Women', M: 'Men' };
const page = document.getElementById('v-rc');
const place = document.getElementById('rcbody');
const load = once('/data/record_book.json');

function holderLine(holder) {
  let name = holder.name;
  if (holder.wg_id) {
    name = make('a', '', holder.name);
    name.href = `/athlete?id=${holder.wg_id}`;
  }
  return make('span', 'rc-who', ...[name, ' ', flagIcon(holder.country), holder.country].filter(Boolean),
    ...(holder.place ? [make('span', 'rc-at', holder.place)] : []),
    ...(holder.one_source ? [make('span', 'rc-at', 'One source only')] : []));
}

function cell(best, decimals, unit) {
  if (!best) return make('td', '', '—');
  const more = best.more ? make('span', 'rc-who', `+${best.more} more`) : null;
  return make('td', '', make('b', '', best.value.toFixed(decimals) + unit), make('small', '', ...best.holders.map(holderLine), more));
}

function line(championship, marks) {
  const year = make('td', 'y', String(championship.year));
  if (championship.compulsory) year.append(make('small', '', `Compulsory routine, ${championship.compulsory}`));
  return make('tr', championship.compulsory ? 'xsp' : '', year,
    ...marks.map(([mark, , decimals, unit]) => cell(championship.marks[mark], decimals, unit)));
}

// a line with the years of the rules stands above the first championships of each period
function withRules(championships, marks) {
  let rules = '';
  return championships.flatMap((championship) => {
    const lines = [line(championship, marks)];
    if (championship.rules !== rules) {
      rules = championship.rules;
      const heading = make('td', '', `Total scores under the rules ${rules}`);
      heading.colSpan = marks.length + 1;
      lines.unshift(make('tr', 'era', heading));
    }
    return lines;
  });
}

function table(championships) {
  const marks = MARKS.filter(([mark]) => championships.some((championship) => championship.marks[mark]));
  const head = make('tr', '', make('th', '', 'Year'), ...marks.map(([, name]) => make('th', '', name)));
  return make('div', 'axtb', make('div', 'axscroll',
    make('table', 'rct', make('thead', '', head), make('tbody', '', ...withRules(championships, marks)))));
}

if (page) {
  const chosen = { discipline: 'TRA', gender: 'Women' };
  let state = null;
  const draw = async () => {
    const book = await load();
    const own = book.competitions[state.scope].filter((one) => one.discipline === chosen.discipline && one.gender === chosen.gender);
    place.replaceChildren(own.length ? table(own) : make('p', 'rc-none', 'This discipline is not in these competitions.'));
  };
  const group = (selector, pick) => {
    const buttons = [...page.querySelectorAll(selector)];
    buttons.forEach((button) => button.addEventListener('click', () => {
      choose(buttons, button);
      pick(button.dataset);
      draw();
    }));
  };
  group('[data-rd]', ({ rd }) => { chosen.discipline = rd; });
  group('[data-rg]', ({ rg }) => { chosen.gender = GENDERS[rg]; });
  state = withScope(page, draw);
}
