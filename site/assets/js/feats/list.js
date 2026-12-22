// Every feat, in groups that are questions, by discipline and for women and men.
import { DISCIPLINES, chips, detail, safe, tag } from './words.js';

const FILTERS = {
  discipline: { label: 'Discipline', choices: [['', 'Everything'], ...Object.entries(DISCIPLINES)] },
  gender: { label: 'Women or men', choices: [['', 'Women and men'], ['Women', 'Women'], ['Men', 'Men']] },
};
const row = (fact) => `<article class="ft-fact"><h3>${safe(fact.title)}</h3><p class="ft-text">${safe(fact.text)}</p>
  ${tag(fact)}${detail(fact)}</article>`;
const group = ({ name, rows }) => `<details class="ft-group"><summary>${name}<i>${rows.length}</i></summary>
  ${rows.map(row).join('')}</details>`;

export function showList(box, { facts, groups }) {
  const chosen = { discipline: '', gender: '' };
  const fits = (fact) => (!chosen.discipline || fact.disciplines.includes(chosen.discipline))
    && (!chosen.gender || fact.gender === chosen.gender);
  const bar = ([key, { label, choices }]) => `<div data-filter="${key}">${chips(choices, chosen[key], label)}</div>`;

  function draw() {
    const found = groups.map((name) => ({ name, rows: facts.filter((fact) => fact.group === name && fits(fact)) }));
    box.innerHTML = `<h2>All the feats</h2><p>${facts.length} feats, each one with its source. Open a question.</p>
      ${Object.entries(FILTERS).map(bar).join('')}${found.filter(({ rows }) => rows.length).map(group).join('')}`;
  }

  box.addEventListener('click', (event) => {
    const button = event.target.closest('.ft-chips button');
    if (!button) return;
    const { filter } = button.closest('[data-filter]').dataset;
    chosen[filter] = button.dataset.value;
    draw();
    box.querySelector(`[data-filter="${filter}"] [aria-pressed="true"]`).focus({ preventScroll: true });
  });
  draw();
}
