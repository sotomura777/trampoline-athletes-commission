// Two notes under the results of an athlete: the country represented on that day, when it was another one (/data/represented.json),
// and the places that only one source gives (/data/one_source.json, or the file of the athlete when it is
// from outside Europe: world/athletes.js).
import { flag, make } from './preview/parts.js';

const card = document.getElementById('axcard');
let loading = null;

const read = (name) => fetch(`/data/${name}.json`).then((answer) => answer.json());
const load = () => {
  loading ||= Promise.all([read('represented'), read('one_source')]);
  return loading;
};

async function mark() {
  const rows = [...card.querySelectorAll('tr[data-competition]:not([data-noted])')];
  if (!rows.length || !card.offsetParent) return;
  rows.forEach((row) => { row.dataset.noted = ''; });
  const { athlete } = rows[0].dataset;
  const [represented, oneSource] = await load();
  const note = (result, ...words) => {
    const row = rows.find(({ dataset }) => Number(dataset.competition) === result.competition_id && dataset.category === result.category);
    if (row) row.cells[2].append(make('small', '', ...words));
  };
  (represented.athletes[athlete] || []).forEach((result) => note(result, 'Representing ', flag(result.country)));
  const fromOne = oneSource.athletes[athlete] || window.TAC_DATA.oneSource?.[athlete] || [];
  fromOne.forEach((result) => note(result, 'One source only'));
}

if (card) {
  new MutationObserver(mark).observe(card, { childList: true });
  mark();
}
