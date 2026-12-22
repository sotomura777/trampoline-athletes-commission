// National records on /countries. Reads /data/national_records/<country>.json.
// The page (generator/prototype/site_data.py) leaves an empty place, #corecords, each time a country is chosen.
import { make } from '../preview/parts.js';
import { DISCIPLINES, MARKS, inNumbers, inWords, newestFirst, read, rules } from './marks.js';

const NOTE = 'Best completed routine or pass of an athlete who represented this federation on that day. Each mark is divided only by the'
  + ' changes of the code that affect it, and different periods are never compared. Trampoline: time of flight entered the score in 2011,'
  + ' horizontal displacement and execution out of 20 in 2017, new difficulty bonuses in 2025. Double mini: execution out of 20 since'
  + ' 2022. Tumbling: difficulty values changed in 2017, execution is out of 20 since 2022, and men have a new difficulty bonus since'
  + ' 2025. Until 2021 the first trampoline qualification routine was compulsory (2 elements counted for difficulty until 2016, then 4),'
  + ' so each version has its own records. Seniors, from the result books we hold since 2009: major competitions and other international'
  + ' competitions approved by the federation, team finals included.';

const body = document.getElementById('cobody');
const withPage = () => new Set(window.TAC_DATA.A.map(([wgId]) => wgId));

function athleteName(record, pages) {
  if (!pages.has(record.wg_id)) return record.name;
  const link = make('a', '', record.name);
  link.href = `/athlete?id=${record.wg_id}`;
  return link;
}

function cell(record, pages) {
  if (!record) return make('td', 'n', '—');
  const place = [record.event, record.year, record.phase].filter(Boolean).join(' · ');
  return make('td', 'n', make('b', '', inNumbers(record.mark, record.value)),
    make('small', '', athleteName(record, pages), make('br'), place, make('br'), make('i', '', inWords(record.period))));
}

function rowsOf(group, marks, pages) {
  const columns = marks.map((mark) => group.bests.filter((record) => record.mark === mark).sort(newestFirst));
  const height = Math.max(...columns.map((column) => column.length));
  return Array.from({ length: height }, (_, line) => make('tr', group.compulsory ? 'xsp' : '',
    make('td', '', group.title), ...columns.map((column) => cell(column[line], pages))));
}

function oneTable(discipline, gender, records, pages) {
  const marks = Object.keys(MARKS).filter((mark) => records.some((record) => record.mark === mark));
  const heading = make('tr', '', make('th', '', 'Rules'), ...marks.map((mark) => make('th', 'n', MARKS[mark])));
  const lines = rules(discipline, records).flatMap((group) => rowsOf(group, marks, pages));
  const name = discipline === 'TRA' ? 'Trampoline individual' : DISCIPLINES[discipline];
  return [
    make('h4', 'nrh', make('span', `tg ${discipline.toLowerCase()}`, discipline), ` ${name} · ${gender}`),
    make('div', 'axscroll', make('table', 'nrt', make('thead', '', heading), make('tbody', '', ...lines))),
  ];
}

async function fill() {
  const place = body.querySelector('#corecords:not([data-filled])');
  if (!place) return;
  place.dataset.filled = '';
  const found = await read('national_records', place.dataset.country);
  if (!found) return;
  const pages = withPage();
  const tables = Object.keys(DISCIPLINES).flatMap((discipline) => ['Women', 'Men'].flatMap((gender) => {
    const records = found.records.filter((record) => record.discipline === discipline && record.gender === gender);
    return records.length ? oneTable(discipline, gender, records, pages) : [];
  }));
  place.replaceWith(make('div', 'axtb', make('h3', '', 'National records ', make('small', '', 'by rules')), ...tables,
    make('p', 'axnone', NOTE)));
}

if (body) {
  new MutationObserver(fill).observe(body, { childList: true });
  fill();
}
