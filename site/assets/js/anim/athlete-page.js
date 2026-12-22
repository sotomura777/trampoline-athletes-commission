// Athlete page: puts the medals in the card each time an athlete is shown.
import { medalDrop } from './medals.js';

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
}

if (card) {
  new MutationObserver(dress).observe(card, { childList: true });
  dress();
}
