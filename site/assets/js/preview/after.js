// What happened: the final and how many of the expected finalists were in it.
import { bigName, flag, keyOf, make, section } from './parts.js';

export function result(block) {
  const { finalists, expected_finalists: expected, expected_who_made_it: right } = block.result;
  const favourites = new Set(block.expected_final.map(keyOf));
  const rows = finalists.map((finalist) => make('li', finalist.place <= 3 ? `medal m${finalist.place}` : '',
    make('i', '', String(finalist.place)),
    make('div', 'cp-who', make('div', 'cp-meta', flag(finalist.country),
      favourites.has(keyOf(finalist.wg_ids)) ? make('span', 'cp-in', 'Expected') : null), make('h3', '', bigName(finalist.name))),
    make('b', 'cp-score', finalist.score.toFixed(2))));
  return section('The final', 'What happened',
    make('p', 'cp-note', `${right} of the ${expected} expected finalists were in the final.`),
    make('ol', 'cp-stage cp-result', ...rows));
}
