// The page: one tall section per era with a pinned stage. Scrolling moves the athletes; every beat is one jump.
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const photos = {};
[
  ['flight', '/assets/img/eras/flight.webp'],
  ['portrait', '/assets/img/eras/portrait.webp'],
].forEach(([k, f]) => {
  photos[k] = new Image();
  photos[k].onload = () => {
    photos[k].ok = true;
    dirty = true;
  };
  photos[k].src = f;
});
let dirty = true;

const names = b => b.who.filter(w => w.name).map(w => esc(w.name));
function beatHTML(e, b) {
  if (b.kind === 'open')
    return `<h2 class="era">${e.name
      .split(' ')
      .map(t => `<span>${esc(t)}</span>`)
      .join(
        ' ',
      )}</h2><p class="years">${e.from} to ${e.to}</p><p class="lead">${esc(b.line)}</p>${e.id === 'pioneer' ? '<p class="hint">Scroll to jump through the story, or <a href="/eras?data=pioneer">go straight to the data</a>.</p>' : ''}`;
  if (b.kind === 'feat') return `<p class="year">${b.year}</p><h3>${esc(b.title)}</h3><p>${esc(b.text)}</p>`;
  const rows = (b.records || [])
    .map(r => `<tr><th scope="row">${r[0]}</th><td><b>${r[1]}</b>${esc(r[2])}</td><td><b>${r[3]}</b>${esc(r[4])}</td></tr>`)
    .join('');
  return `<h3 class="ruled">They ruled the era</h3><ul class="rulers">${b.who.map(w => `<li><b>${esc(w.name)}</b>${esc(w.note)}</li>`).join('')}</ul>
    ${rows ? `<table><thead><tr><td></td><th scope="col">Women</th><th scope="col">Men</th></tr></thead><tbody>${rows}</tbody></table>` : ''}${b.foot ? `<p class="foot">${esc(b.foot)}</p>` : ''}`;
}
document.getElementById('eras').innerHTML = ERAS.map(
  e => `<section class="era-s ${e.id}" id="${e.id}" style="height:${e.beats.length * 100 + 40}vh" aria-label="${esc(e.name)}"><div class="pin"><canvas aria-hidden="true"></canvas>
  <div class="words">${e.beats.map(b => `<article class="beat ${b.kind}">${beatHTML(e, b)}</article>`).join('')}</div></div></section>`,
).join('');
document.getElementById('line').innerHTML = ERAS.map(
  e => `<a href="#${e.id}"><i><b></b></i><span>${e.from}</span><em>${esc(e.name)}</em></a>`,
).join('');

const S = ERAS.map(e => {
  const el = document.getElementById(e.id);
  return {
    e,
    el,
    cv: el.querySelector('canvas'),
    beats: [...el.querySelectorAll('.beat')],
    q: 0,
    link: document.querySelector(`#line a[href="#${e.id}"]`),
  };
});
function size() {
  const d = Math.min(2, devicePixelRatio || 1);
  S.forEach(s => {
    const r = s.cv.parentElement.getBoundingClientRect();
    s.W = r.width;
    s.H = r.height;
    s.cv.width = r.width * d;
    s.cv.height = r.height * d;
    s.d = d;
  });
  dirty = true;
}
const last = (t, k) => t.name.split(' ').slice(k).join(' ');

/* ---------- scroll ---------- */
function read() {
  const vh = innerHeight;
  let on = -1;
  S.forEach((s, k) => {
    const r = s.el.getBoundingClientRect(),
      n = s.e.beats.length,
      room = r.height - s.H,
      p = Math.max(0, Math.min(1, -r.top / room));
    s.goal = p * n;
    s.vis = r.bottom > 0 && r.top < vh;
    if (r.top <= vh * 0.5 && r.bottom > vh * 0.5) on = k;
    s.link.querySelector('b').style.width = p * 100 + '%';
  });
  S.forEach((s, k) => {
    s.link.classList.toggle('on', k === on);
    if (k === on) s.link.setAttribute('aria-current', 'true');
    else s.link.removeAttribute('aria-current');
  });
  document.body.dataset.era = on < 0 ? '' : S[on].e.id;
}
function frame() {
  if (window.STORY_OFF) {
    requestAnimationFrame(frame);
    return;
  } // the data page is open
  read();
  S.forEach(s => {
    if (!s.vis) {
      s.q = s.goal;
      return;
    }
    const d = s.goal - s.q;
    if (Math.abs(d) > 0.0005 || dirty || s.first !== false) {
      s.q = REDUCED || Math.abs(d) < 0.001 ? s.goal : s.q + d * 0.16;
      s.first = false;
      scene(s);
      const n = s.e.beats.length,
        i = Math.min(n - 1, Math.floor(s.q));
      if (i !== s.i) {
        s.i = i;
        s.beats.forEach((b, k) => {
          b.classList.toggle('on', k === i);
          b.classList.toggle('past', k < i);
        });
      }
    }
  });
  dirty = false;
  requestAnimationFrame(frame);
}
// keys and buttons move one beat at a time and stop in the middle of the jump
function go(dir) {
  if (window.STORY_OFF) {
    const k = ERAS.findIndex(e => e.id === document.body.dataset.era) + dir;
    openAddress(dataAddress(ERAS[(k + ERAS.length) % ERAS.length].id));
    return;
  }
  const stops = [];
  S.forEach(s => {
    const top = s.el.offsetTop,
      room = s.el.offsetHeight - s.H,
      n = s.e.beats.length;
    for (let k = 0; k < n; k++) stops.push(top + (room * (k + 0.5)) / n);
  });
  const y = scrollY,
    t = dir > 0 ? stops.find(v => v > y + 8) : [...stops].reverse().find(v => v < y - 8);
  scrollTo({
    top: t === undefined ? (dir > 0 ? document.body.scrollHeight : 0) : t,
    behavior: REDUCED ? 'auto' : 'smooth',
  });
}
document.getElementById('next').onclick = () => go(1);
document.getElementById('prev').onclick = () => go(-1);
addEventListener('keydown', ev => {
  if (window.STORY_OFF && /Up|Down/.test(ev.key)) return;
  if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') {
    ev.preventDefault();
    go(1);
  }
  if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') {
    ev.preventDefault();
    go(-1);
  }
});
// the first jump of an era, in the middle of the flight
const jump = s => scrollTo({ top: s.el.offsetTop + ((s.el.offsetHeight - s.H) * 0.5) / s.e.beats.length, behavior: 'instant' });
document.getElementById('line').onclick = ev => {
  const a = ev.target.closest('a');
  if (!a) return;
  ev.preventDefault();
  const id = a.getAttribute('href').slice(1);
  if (window.STORY_OFF) openAddress(dataAddress(id));
  else jump(S.find(x => x.e.id === id));
};
addEventListener('resize', size);
size();
document.fonts.ready.then(() => {
  dirty = true;
});
requestAnimationFrame(frame);
