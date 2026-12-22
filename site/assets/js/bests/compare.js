// The personal bests of two athletes side by side, for the comparison on the athlete page: window.TACBests.compare().
// Only the same mark under the same rules can be compared, and the latest rules that both have are used.
import { DISCIPLINES, MARKS, inNumbers, inWords, newestFirst, read } from './marks.js';

const ready = {};

function smallNote(best, rival) {
  if (!best.small && !rival.small) return '';
  if (best.small && rival.small) return ' · both in smaller competitions';
  return ` · ${best.small ? 'left' : 'right'} in a smaller competition`;
}

function pairs(first, second) {
  const same = (one, other) => ['discipline', 'mark', 'period', 'compulsory'].every((key) => one[key] === other[key]);
  return Object.entries(DISCIPLINES).flatMap(([discipline, name]) => Object.entries(MARKS).flatMap(([mark, title]) => {
    const own = first.filter((best) => best.discipline === discipline && best.mark === mark && !best.compulsory).sort(newestFirst);
    const best = own.find((one) => second.some((other) => same(one, other)));
    if (!best) return [];
    const rival = second.find((other) => same(best, other));
    const shown = (value) => Number(inNumbers(mark, value));
    const label = `${title} · ${name.toLowerCase()} · ${inWords(best.period)}${smallNote(best, rival)}`;
    return [{ label, first: shown(best.value), second: shown(rival.value) }];
  }));
}

// what is ready now; when the files are still on their way, an empty list, and `again` is called once they arrive
function compare(first, second, again) {
  if (ready[first] && ready[second]) return pairs(ready[first], ready[second]);
  Promise.all([first, second].map(async (wgId) => {
    const found = await read('bests', wgId);
    ready[wgId] = found ? found.bests : [];
  })).then(again);
  return [];
}

window.TACBests = { compare };
