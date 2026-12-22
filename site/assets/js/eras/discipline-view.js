// The eras of double mini and of tumbling: one page per discipline, one address per era (?data=<era>).
const page = document.getElementById('data');
const line = document.getElementById('line');
const buttons = { prev: document.getElementById('prev'), next: document.getElementById('next') };
const DISCIPLINE = document.title;
let shown = 0;

function eraAsked() {
  const id = new URLSearchParams(location.search).get('data');
  return Math.max(0, ERAS.findIndex(era => era.id === id));
}

function paintLine() {
  line.innerHTML = ERAS.map((era, k) =>
    `<a href="${dataAddress(era.id)}" class="${k === shown ? 'on' : ''}"${k === shown ? ' aria-current="page"' : ''}>
      <i><b></b></i><span>${era.from}</span><em>${esc(era.name)}</em></a>`).join('');
  buttons.prev.disabled = shown === 0;
  buttons.next.disabled = shown === ERAS.length - 1;
}

function showEra() {
  shown = eraAsked();
  const era = ERAS[shown];
  page.className = era.id;
  page.innerHTML = dataHTML(era, shown);
  document.title = `${era.name} · ${DISCIPLINE}`;
  // the links to the other disciplines stand over the page, in the colour of its text
  document.getElementById('ed-top').style.color = getComputedStyle(page).color;
  paintLine();
  scrollTo({ top: 0, behavior: 'instant' });
  // the opening picture listens to this: assets/js/eras/pass-header.js
  document.dispatchEvent(new CustomEvent('era-shown'));
}

function openEra(k) {
  history.pushState(null, '', dataAddress(ERAS[k].id));
  showEra();
}

document.addEventListener('click', event => {
  const link = event.target.closest(`a[href^="${ERAS_PATH}?data="]`);
  if (!link || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey) return;
  event.preventDefault();
  openEra(ERAS.findIndex(era => dataAddress(era.id) === link.getAttribute('href')));
});
buttons.prev.addEventListener('click', () => openEra(shown - 1));
buttons.next.addEventListener('click', () => openEra(shown + 1));
addEventListener('popstate', showEra);
showEra();
