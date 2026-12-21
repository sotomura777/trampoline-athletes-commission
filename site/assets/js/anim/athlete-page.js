// Athlete page: puts the medals and the time of flight in the card each time an athlete is shown.
import { flightTime } from './flight-time.js';
import { medalDrop } from './medals.js';

const TIME_OF_FLIGHT = 3; // number of this record in TAC_DATA.PB: 0 score, 1 execution, 2 difficulty, 3 time of flight, 4 HD
const PHASES = { q: 'qualification', s: 'semifinal', f: 'final' };

// the personal bests of the data file, with names instead of positions
const personalBests = (id) => (TAC_DATA.PB[id] || []).map(([discipline, era, special, record, value, event, year, phase]) => ({
  discipline, era, special: Boolean(special), record, value, event: TAC_DATA.EVN[event], year, phase: PHASES[phase],
}));

// best time of flight in the most recent era: eras are never compared
function latestTimeOfFlight(id) {
  return personalBests(id)
    .filter((best) => best.discipline === 'TRA' && best.record === TIME_OF_FLIGHT && !best.special)
    .sort((a, b) => b.era.localeCompare(a.era))[0];
}

const card = document.getElementById('axcard');
let lastId = null;

function dress() {
  const panel = card.querySelector('.sx');
  if (!panel || panel.dataset.moving) return;
  panel.dataset.moving = 'yes';
  const link = card.querySelector('.axlink');
  const id = link ? new URL(link.href).searchParams.get('id') : null;
  const discipline = (panel.className.match(/\bsx-(tra|dmt|tum)\b/) || [])[1];
  const fresh = id !== lastId;
  lastId = id;

  const row = panel.querySelector('.sx-md');
  if (row) {
    const count = (name) => Number(row.querySelector(name).textContent);
    const medals = medalDrop({ gold: count('.g'), silver: count('.s'), bronze: count('.b') }, discipline, fresh);
    row.classList.add('md-row');
    row.querySelectorAll('span').forEach((circle) => circle.remove());
    row.prepend(medals);
  }

  const best = discipline === 'tra' && id ? latestTimeOfFlight(id) : null;
  const facts = panel.querySelector('.sx-car');
  if (!best || !facts) return;
  const woman = /Women/.test(panel.querySelector('.sx-hd').textContent);
  const name = panel.querySelector('.sx-nm h3').innerText.replace(/\s+/g, ' ');
  const where = `Best under the ${best.era.replace('-', '–')} rules: ${best.event} ${best.year}, ${best.phase}`;
  facts.after(flightTime({ name, seconds: best.value, where, woman }));
}

if (card) {
  new MutationObserver(dress).observe(card, { childList: true });
  dress();
}
