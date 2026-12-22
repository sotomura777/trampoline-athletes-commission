// Athlete page: puts the medals and the time of flight in the card each time an athlete is shown.
import { flightTime } from './flight-time.js';
import { medalDrop } from './medals.js';
import { newestFirst, read } from '../bests/marks.js';

// best time of flight in the most recent period of the rules: different periods are never compared
async function latestTimeOfFlight(id) {
  const found = await read('bests', id);
  return found?.bests.filter((best) => best.mark === 'time_of_flight' && !best.compulsory).sort(newestFirst)[0];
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

  if (discipline === 'tra' && id) addTimeOfFlight(panel, id);
}

async function addTimeOfFlight(panel, id) {
  const best = await latestTimeOfFlight(id);
  const facts = panel.querySelector('.sx-car');
  if (!best || !facts) return;
  const woman = /Women/.test(panel.querySelector('.sx-hd').textContent);
  const name = panel.querySelector('.sx-nm h3').innerText.replace(/\s+/g, ' ');
  const place = [`${best.event} ${best.year}`, best.phase].filter(Boolean).join(', ');
  const where = `Best under the ${best.period.replace('-', '–')} rules: ${place}`;
  facts.after(flightTime({ name, seconds: best.value, where, woman }));
}

if (card) {
  new MutationObserver(dress).observe(card, { childList: true });
  dress();
}
