// The words of a feat, the same in the three parts of the page: the easy sentence, then the detail and the source for who wants them.
export const DISCIPLINES = { TRA: 'Trampoline', SYN: 'Synchronised', DMT: 'Double mini', TUM: 'Tumbling' };
const NAMES = { ...DISCIPLINES, all: 'All disciplines' };
const GENDERS = { Women: 'women', Men: 'men', both: 'women and men', Mixed: 'mixed pairs' };

export const safe = (text) => text.replace(/[&<>"']/g, (letter) => `&#${letter.charCodeAt(0)};`);

export function tag(fact) {
  const disciplines = fact.disciplines.map((discipline) => NAMES[discipline]).join(' and ');
  const estimate = fact.estimated && 'an estimate from the time of flight';
  return `<p class="ft-tag">${[disciplines, GENDERS[fact.gender], estimate].filter(Boolean).join(', ')}</p>`;
}

export function detail({ detail: text, source }) {
  const name = safe(source.name);
  const link = source.url ? `<a href="${safe(source.url)}" target="_blank" rel="noopener">${name}</a>` : name;
  return `<details class="ft-more"><summary>The detail</summary><p>${safe(text)}</p>
    <p class="ft-source">Source: ${link}</p></details>`;
}

export const words = (fact) => `<h2>${safe(fact.title)}</h2><p class="ft-text">${safe(fact.text)}</p>${tag(fact)}${detail(fact)}`;

export const chips = (choices, chosen, label) => {
  const button = ([value, name]) => `<button type="button" data-value="${value}" aria-pressed="${value === chosen}">${name}</button>`;
  return `<div class="ft-chips" role="group" aria-label="${label}">${choices.map(button).join('')}</div>`;
};
