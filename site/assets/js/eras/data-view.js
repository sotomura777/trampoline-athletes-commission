// The fixed page of each era: draws what is in data.js and moves between the story and the data.
const STAT = {
  score: 'Best final score',
  D: 'Highest difficulty',
  E: 'Best execution',
  T: 'Time of flight',
  H: 'Closest to the cross',
};
// one small solid drawing per measure, in the colour of the text
const MARK = {
  score: '<path d="M4 34h32v-9H27V6H13v11H4z"/>',
  D: '<path d="M20 4a16 16 0 1 1-16 16h5a11 11 0 1 0 11-11z"/><path d="M22 0v13l-10-6.500z"/>',
  E: '<circle cx="20" cy="5" r="4.500"/><path d="M15.500 11h9l-1.500 13-1 15h-4l-1-15z"/>',
  T: '<path d="M16 0h8v4h-8z"/><path fill-rule="evenodd" d="M20 6a16 16 0 1 0 0 32 16 16 0 0 0 0-32zm0 5a11 11 0 1 1 0 22 11 11 0 0 1 0-22z"/><path d="M18 13h4v11h-4z"/>',
  H: '<path d="M16 2h8v14h14v8H24v14h-8V24H2v-8h14z"/>',
};
const mark = k => `<svg viewBox="0 0 40 40" aria-hidden="true">${MARK[k]}</svg>`;

// titles per athlete: most titles first; level on number, Olympic then world titles decide who is named first
function tally(era, side) {
  const all = {};
  DATA[era].titles.forEach(t =>
    t[side].forEach(p => {
      const n = p.split(', ')[0];
      (all[n] = all[n] || { name: n, O: 0, W: 0, E: 0, sum: 0 })[t.kind]++;
      all[n].sum++;
    }),
  );
  const key = a => a.sum * 1e4 + a.O * 100 + a.W * 10,
    list = Object.values(all).sort((a, b) => key(b) - key(a));
  return {
    top: list.filter(a => key(a) === key(list[0])),
    next: list.filter(a => key(a) !== key(list[0]) && a.sum > 1).slice(0, 3),
  };
}
const dots = a => ['O', 'W', 'E'].map(k => `<i class="${k}"></i>`.repeat(a[k])).join('');
const inWords = a =>
  ['O', 'W', 'E']
    .filter(k => a[k])
    .map(k => `${a[k]} ${KIND[k][1]}`)
    .join(', ');
function champion(era, side) {
  const { top, next } = tally(era, side),
    n = top[0].sum;
  return `<div class="most"><b class="count">${n}</b>${top.map(a => `<h4>${esc(a.name)}</h4><p class="discs">${dots(a)}</p><p>${inWords(a)}</p>`).join('')}${next.length ? `<p class="next">${next.map(a => `${esc(a.name)} ${a.sum}`).join('<br>')}</p>` : ''}</div>`;
}
const people = l =>
  l.length
    ? l
        .map(p => {
          const [n, c] = p.split(', ');
          return `<span>${esc(n)} <small>${c}</small></span>`;
        })
        .join('')
    : '<span class="away">won outside Europe</span>';

function dataHTML(e, k) {
  const d = DATA[e.id],
    next = ERAS[(k + 1) % ERAS.length];
  return `<header><canvas aria-hidden="true"></canvas><div class="words"><h1 class="era">${e.name
    .split(' ')
    .map(t => `<span>${esc(t)}</span>`)
    .join(' ')}</h1><p class="years">${e.from} to ${d.open ? 'today' : e.to}</p><p class="lead">${esc(e.beats[0].line)}</p></div></header>
  <section><h2>The score</h2><div class="sum">${d.score.map(([l, t, fresh]) => `<p class="${fresh ? 'fresh' : ''}"><b>${l}</b><span>${t}${fresh ? ' <em>new</em>' : ''}</span></p>`).join('')}</div></section>
  <section><h2>What changed</h2><ol class="changes">${d.changes.map(([y, t]) => `<li><b>${y}</b><span>${esc(t)}</span></li>`).join('')}</ol></section>
  <section class="mirror"><h2>The records</h2>${d.records.length ? `<div class="row head"><p>Women</p><i></i><p>Men</p></div>${d.records.map(([s, w, wn, m, mn]) => `<div class="row"><p><b>${w}</b>${esc(wn)}</p><h3>${mark(s)}${STAT[s]}</h3><p><b>${m}</b>${esc(mn)}</p></div>`).join('')}` : '<p class="none">Scores from before 2000 are not in our database yet.</p>'}</section>
  <section class="mirror"><h2>Most titles</h2><div class="row head"><p>Women</p><i></i><p>Men</p></div><div class="row tops">${champion(e.id, 'women')}<i></i>${champion(e.id, 'men')}</div><p class="key"><span class="discs"><i class="O"></i></span>Olympic <span class="discs"><i class="W"></i></span>World <span class="discs"><i class="E"></i></span>European</p></section>
  <section class="mirror"><h2>Every champion</h2><div class="row head"><p>Women</p><i></i><p>Men</p></div>${d.titles.map(t => `<div class="row year-row ${t.kind}"><p>${people(t.women)}</p><h3><b>${t.year}</b>${KIND[t.kind][1]}</h3><p>${people(t.men)}</p></div>`).join('')}</section>
  <section class="onward"><a href="/eras?era=${e.id}">Watch the story of this era</a><a class="big" href="${dataAddress(next.id)}"><small>${k + 1 < ERAS.length ? 'Next' : 'Back to the first'}</small>${esc(next.name)}</a></section>`;
}

/* ---------- moving between the story and the data ---------- */
const page = document.getElementById('data'),
  mode = document.getElementById('mode');
// every era has its own address: /eras?data=dawn is the data, /eras?era=dawn the story
const asked = name => new URLSearchParams(location.search).get(name);
const dataAddress = id => '/eras?data=' + id;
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
    document.title = `${e.name} in numbers · Trampoline Athletes' Commission`;
    scrollTo({ top: 0, behavior: 'instant' });
    paint();
  } else {
    shown = -1;
    page.innerHTML = '';
    mode.textContent = 'See the data';
    mode.href = dataAddress('pioneer');
    document.title = "Eras of trampoline · Trampoline Athletes' Commission";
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
