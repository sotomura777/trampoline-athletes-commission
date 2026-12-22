// The trampoline page: moves between the story and the data.
/* ---------- moving between the story and the data ---------- */
const page = document.getElementById('data'),
  mode = document.getElementById('mode');
// every era has its own address: /eras?data=dawn is the data, /eras?era=dawn the story
const asked = name => new URLSearchParams(location.search).get(name);
const eraOf = () =>
  Math.max(
    0,
    ERAS.findIndex(e => e.id === asked('data')),
  );
const inData = () => asked('data') !== null;
function openAddress(address) {
  history.pushState(null, '', address);
  route();
}
let shown = -1;
function paint() {
  // the opening picture: the champions of the era standing on their bed
  if (shown < 0) return;
  const e = ERAS[shown],
    cv = page.querySelector('canvas'),
    r = cv.parentElement.getBoundingClientRect(),
    d = Math.min(2, devicePixelRatio || 1);
  cv.width = r.width * d;
  cv.height = r.height * d;
  scene({ e, cv, d, W: r.width, H: r.height, q: e.beats.length - 0.3 });
}
function route(first) {
  const data = inData();
  document.body.classList.toggle('is-data', data);
  window.STORY_OFF = data;
  if (data) {
    shown = eraOf();
    const e = ERAS[shown];
    page.className = e.id;
    page.innerHTML = dataHTML(e, shown);
    document.body.dataset.era = e.id;
    S.forEach((s, k) => {
      s.link.classList.toggle('on', k === shown);
      s.link.querySelector('b').style.width = k === shown ? '100%' : 0;
      s.link.toggleAttribute('aria-current', k === shown);
    });
    mode.textContent = 'Back to the story';
    mode.href = '/eras?era=' + e.id;
    document.title = `${e.name} in numbers · European Trampoline Athletes' Group`;
    scrollTo({ top: 0, behavior: 'instant' });
    paint();
  } else {
    shown = -1;
    page.innerHTML = '';
    mode.textContent = 'See the data';
    mode.href = dataAddress('pioneer');
    document.title = "Eras of trampoline · European Trampoline Athletes' Group";
    size();
    const s = S.find(x => x.e.id === asked('era'));
    if (s) jump(s);
    else if (!first) scrollTo({ top: 0, behavior: 'instant' });
  }
}
document.getElementById('all').innerHTML = ERAS.map(
  e => `<a href="${dataAddress(e.id)}"><b>${esc(e.name)}</b><span>${e.from} to ${DATA[e.id].open ? 'today' : e.to}</span></a>`,
).join('');
document.addEventListener('click', event => {
  const a = event.target.closest('a[href^="/eras"]');
  if (!a || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey) return;
  event.preventDefault();
  openAddress(a === mode && !inData() ? dataAddress(document.body.dataset.era || 'pioneer') : a.getAttribute('href'));
});
addEventListener('popstate', () => route());
addEventListener('resize', paint);
document.fonts.ready.then(paint);
route(true);
