// How many senior seasons an athlete has (/data/senior_seasons.json): on the athlete page, in the empty place [data-seasons] that
// generator/prototype/site_select.py leaves, and in the comparison of two athletes, through window.TACSeasons.compare().
import { make } from './preview/parts.js';

const card = document.getElementById('axcard');
const NONE = { seasons: 0 }; // only junior, regional or test competitions
let loading = null;
let athletes = null;

function load() {
  loading ||= fetch('/data/senior_seasons.json').then((answer) => answer.json()).then((file) => {
    athletes = file.athletes;
  }).catch((error) => {
    loading = null;
    throw error;
  });
  return loading;
}

const seasonsOf = (wgId) => athletes[wgId] || NONE;

function period({ first, last }) {
  if (!first) return '';
  return first === last ? String(first) : `${first} – ${last}`;
}

async function fill() {
  const place = card.querySelector('[data-seasons]:not([data-filled])');
  if (!place || !card.offsetParent) return;
  place.dataset.filled = '';
  try {
    await load();
  } catch {
    place.textContent = '—';
    return;
  }
  const own = seasonsOf(place.dataset.seasons);
  place.replaceChildren(String(own.seasons), make('i', '', period(own)));
}

// what is ready now; when the file is still on its way, nothing, and `again` is called once it arrives
function compare(first, second, again) {
  if (athletes) return { first: seasonsOf(first).seasons, second: seasonsOf(second).seasons };
  load().then(again).catch(() => {});
  return null;
}

window.TACSeasons = { compare };

if (card) {
  new MutationObserver(fill).observe(card, { childList: true });
  fill();
}
