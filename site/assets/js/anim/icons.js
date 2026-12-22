// Icons that move like the real object: when pressed, when the mouse arrives and the first time they are seen.
// The approved icons keep their places; the menu and the title of each page get theirs from the same family.
import { APPROVED, METALS } from './icon-art.js';
import { ADDED } from './icon-art-more.js';
import { still } from './pen.js';

const ART = { ...APPROVED, ...ADDED };
const PAGE_ICON = {
  tra: 'home', dmt: 'doubleMini', tum: 'tumbling',
  ranking: 'powerRanking', race: 'race', preview: 'search', leaders: 'statistics', records: 'recordBook', eras: 'calendar',
  athlete: 'commission', countries: 'results', stats: 'ideas', rules: 'proposals', data: 'search',
  awards: 'results', champions: 'race', hof: 'hallOfFame', legends: 'legends',
  votes: 'votes', proposals: 'proposals', guide: 'guide', submit: 'proposals',
  commission: 'commission', roadmap: 'guide', why: 'ideas',
  calendar: 'calendar', predict: 'predictions', live: 'live', news: 'ideas',
};
const TITLED = ['ranking', 'race', 'preview', 'leaders', 'records', 'athlete', 'countries', 'rules', 'data', 'awards', 'champions', 'hof',
  'legends', 'votes', 'proposals', 'guide', 'calendar', 'predict', 'live'];
const COUNT_MS = 800;

const drawing = (name) => `<svg class="mi-art" viewBox="0 0 48 48" aria-hidden="true">${ART[name]}</svg>`;

function countUp(number) {
  const final = Number(number.dataset.final || number.textContent);
  number.dataset.final = final;
  const start = performance.now();
  (function next(now) {
    const t = Math.min(1, Math.max(0, (now - start) / COUNT_MS));
    number.textContent = (final * (1 - (1 - t) ** 3)).toFixed(2);
    if (t < 1) requestAnimationFrame(next);
  })(start);
}

function play(art) {
  if (still || !art) return;
  art.classList.remove('mi-go');
  void art.getBoundingClientRect();
  art.classList.add('mi-go');
  const number = art.querySelector('.mi-number');
  if (number) countUp(number);
}

document.body.insertAdjacentHTML('beforeend', `<svg class="mi-metals" width="0" height="0" aria-hidden="true">${METALS}</svg>`);

// the approved icons already on the pages: same drawing, now with parts that move
document.querySelectorAll('svg[role="img"][viewBox="0 0 48 48"]').forEach((art) => {
  const name = (art.getAttribute('aria-label') || '').toLowerCase();
  if (!APPROVED[name]) return;
  art.innerHTML = APPROVED[name];
  art.classList.add('mi-art');
});

document.querySelectorAll('.nav .dd a[data-r], .msheet a[data-r]').forEach((link) => {
  const name = PAGE_ICON[link.dataset.r];
  if (!name) return;
  link.classList.add('mi-link');
  link.insertAdjacentHTML('afterbegin', drawing(name));
});

const firstSight = new IntersectionObserver((entries) => entries.filter((entry) => entry.isIntersecting).forEach((entry) => {
  play(entry.target.querySelector('.mi-art'));
}), { threshold: 0.8 });

// the icon beside the first title of the page that is open
function titleIcon() {
  const route = TAC_ROUTE();
  const title = document.querySelector('.var.on .sh > div:first-child');
  if (!TITLED.includes(route) || !title || title.classList.contains('mi-title')) return;
  title.classList.add('mi-title');
  title.insertAdjacentHTML('afterbegin', `<span class="mi-tile" aria-hidden="true"><span>${drawing(PAGE_ICON[route])}</span></span>`);
  firstSight.observe(title.querySelector('.mi-tile'));
}
addEventListener('tac:route', titleIcon);
titleIcon();

const HOLDERS = '.mi-tile, .mi-link, .mnav a, .itile';
const artOf = (event) => {
  const holder = event.target.closest && event.target.closest(HOLDERS);
  return holder && holder.querySelector('.mi-art');
};
document.addEventListener('pointerdown', (event) => play(artOf(event)));
document.addEventListener('pointerover', (event) => {
  if (event.pointerType !== 'mouse') return;
  const holder = event.target.closest(HOLDERS);
  if (holder && !holder.contains(event.relatedTarget)) play(artOf(event));
});
