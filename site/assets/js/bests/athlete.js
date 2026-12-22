// Personal bests on the page of an athlete. Reads /data/bests/<wg_id>.json.
// The page (generator/prototype/site_select.py) leaves an empty place, [data-bests], each time an athlete is opened.
import { make } from '../preview/parts.js';
import { DISCIPLINES, MARKS, inNumbers, inWords, newestFirst, read, rules } from './marks.js';

const COVERAGE = 'Seniors, from the result books we hold since 2009: World and European Championships, World Cups, Olympic Games,'
  + ' World Games and other international competitions approved by the federation, team finals included.';
const NOTES = {
  TRA: 'Each mark is divided only by the changes of the code that affect it, and different periods are never compared. Until 2021 the'
    + ' first qualification routine was compulsory: only 2 elements counted for difficulty until 2016, then 4. Fewer hard elements change'
    + ` every mark, so the compulsory routine has its own bests, one set for each version. ${COVERAGE}`
    + ' Where the book has only the total, only the score counts.',
  DMT: 'Best pass. Each mark is divided only by the changes of the code that affect it (execution was out of 30 until 2021, out of 20'
    + ` since). ${COVERAGE}`,
};
NOTES.TUM = NOTES.DMT;

const card = document.getElementById('axcard');

// the explanation stays closed until the visitor asks for it
function learnMore(text) {
  return make('details', 'sx-how', make('summary', '', 'Learn more'), make('p', '', text));
}

function oneBest(best) {
  const place = [best.event, best.year, best.phase].filter(Boolean).join(' · ');
  return make('div', '', make('b', '', inNumbers(best.mark, best.value)),
    make('small', '', `${MARKS[best.mark]} · ${inWords(best.period)}`), make('em', '', place));
}

function oneGroup(group) {
  const marks = Object.keys(MARKS);
  const sorted = [...group.bests].sort((a, b) => marks.indexOf(a.mark) - marks.indexOf(b.mark) || newestFirst(a, b));
  return make('div', group.compulsory ? 'grp xsp' : 'grp', make('span', '', group.title), ...sorted.map(oneBest));
}

function oneDiscipline(discipline, bests) {
  const title = make('h4', '', `${DISCIPLINES[discipline]} · personal bests `, make('i', '', 'by rules'));
  return make('div', 'sx-ef', title, make('div', 'sx-efr sx-pbe', ...rules(discipline, bests).map(oneGroup)),
    learnMore(NOTES[discipline]));
}

async function fill() {
  const place = card.querySelector('[data-bests]:not([data-filled])');
  if (!place || !card.offsetParent) return;
  place.dataset.filled = '';
  const found = await read('bests', place.dataset.bests);
  if (!found) {
    const box = place.parentElement;
    place.remove();
    if (!box.childElementCount) box.remove();
    return;
  }
  const own = Object.keys(DISCIPLINES).filter((discipline) => found.bests.some((best) => best.discipline === discipline));
  place.replaceWith(...own.map((discipline) => oneDiscipline(discipline, found.bests)));
}

if (card) {
  new MutationObserver(fill).observe(card, { childList: true });
  fill();
}
