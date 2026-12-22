// The competitions without a results sheet, each one drawn as the sheet that is missing: blank, or with only the totals.
import { ask, element, tally } from './shared.js';

const ROWS = 5;
const COLUMNS = ['D', 'E', 'T'];
const KINDS = [
  { part: 'without_results', name: 'Nothing found', about: 'World Cups of which we have no result at all. Even one medallist helps.',
    title: (sheet) => `Who won the World Cup of ${sheet.city} in ${sheet.year}?` },
  { part: 'totals_only', name: 'Only the totals',
    about: 'We know the places and the totals, not the difficulty, the execution or the time of flight.',
    title: (sheet) => `Do you have the marks of the ${sheet.name}, ${sheet.city} ${sheet.year}?` },
];

function paper(kind) {
  const node = element('span', '', `oq-paper oq-${kind.part}`);
  node.setAttribute('aria-hidden', 'true');
  if (kind.part === 'totals_only') node.append(...COLUMNS.map((column) => element('i', column)), element('i', 'Total'));
  node.append(...Array.from({ length: ROWS }, () => element('u')));
  return node;
}

function sheetNode(sheet, kind) {
  const node = element('li');
  node.id = sheet.id;
  const button = element('button');
  button.type = 'button';
  button.append(element('small', sheet.name), element('b', sheet.city), element('span', `${sheet.year} · ${sheet.country}`), paper(kind));
  button.addEventListener('click', () => ask({ id: sheet.id, title: kind.title(sheet) }));
  node.append(button, tally(sheet.id));
  return node;
}

export function showSheets(data) {
  const kinds = KINDS.filter((kind) => data[kind.part].length);
  const tabs = document.getElementById('oq-tabs');

  function draw(chosen) {
    document.getElementById('oq-about').textContent = chosen.about;
    document.getElementById('oq-sheets').replaceChildren(...data[chosen.part].map((sheet) => sheetNode(sheet, chosen)));
    [...tabs.children].forEach((tab, place) => tab.setAttribute('aria-pressed', String(kinds[place] === chosen)));
  }

  tabs.append(...kinds.map((kind) => {
    const tab = element('button', `${kind.name} (${data[kind.part].length})`);
    tab.type = 'button';
    tab.addEventListener('click', () => draw(kind));
    return tab;
  }));
  if (kinds.length) draw(kinds[0]);
  else tabs.closest('section').hidden = true;

  function show(id) {
    const kind = kinds.find((one) => data[one.part].some((sheet) => sheet.id === id));
    if (kind) draw(kind);
  }
  return { show };
}
