// On the results of an athlete who changed country: the country represented on that day. Reads /data/represented.json.
import { flag, make } from './preview/parts.js';

const card = document.getElementById('axcard');
let loading = null;

const load = () => {
  loading ||= fetch('/data/represented.json').then((answer) => answer.json());
  return loading;
};

async function mark() {
  const rows = [...card.querySelectorAll('tr[data-competition]:not([data-represented])')];
  if (!rows.length || !card.offsetParent) return;
  rows.forEach((row) => { row.dataset.represented = ''; });
  const { athletes } = await load();
  (athletes[rows[0].dataset.athlete] || []).forEach((result) => {
    const row = rows.find(({ dataset }) => Number(dataset.competition) === result.competition_id && dataset.category === result.category);
    if (!row) return;
    row.cells[2].append(make('small', '', 'Representing ', flag(result.country)));
  });
}

if (card) {
  new MutationObserver(mark).observe(card, { childList: true });
  mark();
}
