// The fixed page of an era, the same for every discipline: draws DATA and CHANGES of the discipline whose files are loaded.
const STAT = {
  score: 'Best score',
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
  T:
    '<path d="M16 0h8v4h-8z"/>'
    + '<path fill-rule="evenodd"'
    + ' d="M20 6a16 16 0 1 0 0 32 16 16 0 0 0 0-32zm0 5a11 11 0 1 1 0 22 11 11 0 0 1 0-22z"/><path d="M18 13h4v11h-4z"/>',
  H: '<path d="M16 2h8v14h14v8H24v14h-8V24H2v-8h14z"/>',
};
const mark = k => `<svg viewBox="0 0 40 40" aria-hidden="true">${MARK[k]}</svg>`;

// titles per athlete: most titles first; level on number, Olympic or World Games then world titles decide who is named first
const RANK = ['O', 'G', 'W', 'E'];
function tally(era, side) {
  const all = {};
  for (const title of DATA[era].titles) {
    for (const person of title[side] || []) {
      const [name] = person.split(', ');
      all[name] = all[name] || { name, O: 0, G: 0, W: 0, E: 0, sum: 0 };
      all[name][title.kind]++;
      all[name].sum++;
    }
  }
  const key = a => a.sum * 1e4 + (a.O + a.G) * 100 + a.W;
  const list = Object.values(all).sort((a, b) => key(b) - key(a));
  return {
    top: list.filter(a => key(a) === key(list[0])),
    next: list.filter(a => key(a) !== key(list[0]) && a.sum > 1).slice(0, 3),
  };
}
const dots = a => RANK.map(kind => `<i class="${kind}"></i>`.repeat(a[kind])).join('');
const inWords = a => RANK.filter(kind => a[kind]).map(kind => `${a[kind]} ${KIND[kind][1]}`).join(', ');

function champion(era, side) {
  const { top, next } = tally(era, side);
  const names = top.map(a => `<h4>${esc(a.name)}</h4><p class="discs">${dots(a)}</p><p>${inWords(a)}</p>`).join('');
  const others = next.map(a => `${esc(a.name)} ${a.sum}`).join('<br>');
  return `<div class="most"><b class="count">${top[0].sum}</b>${names}${others ? `<p class="next">${others}</p>` : ''}</div>`;
}

function people(list) {
  if (!list) return '<span class="away">not in our sources yet</span>';
  if (!list.length) return '<span class="away">won outside Europe</span>';
  return list.map(person => {
    const [name, country] = person.split(', ');
    return `<span>${esc(name)} <small>${country}</small></span>`;
  }).join('');
}

const dataAddress = id => `${ERAS_PATH}?data=${id}`;
const SIDES = '<div class="row head"><p>Women</p><i></i><p>Men</p></div>';

function headerHTML(era, open) {
  const name = era.name.split(' ').map(word => `<span>${esc(word)}</span>`).join(' ');
  return `<header><canvas aria-hidden="true"></canvas><div class="words"><h1 class="era">${name}</h1>
    <p class="years">${era.from} to ${open ? 'today' : era.to}</p><p class="lead">${esc(era.line || era.beats[0].line)}</p></div></header>`;
}

function scoreHTML(data) {
  const parts = data.score.map(([letter, text, fresh]) =>
    `<p class="${fresh ? 'fresh' : ''}"><b>${letter}</b><span>${text}${fresh ? ' <em>new</em>' : ''}</span></p>`);
  return `<section><h2>The score</h2><div class="sum">${parts.join('')}</div>${data.marks ? marksHTML(data.marks) : ''}</section>`;
}

function recordsHTML(data) {
  const rows = data.records.map(([measure, women, womenWho, men, menWho]) =>
    `<div class="row"><p><b>${women}</b>${esc(womenWho)}</p><h3>${mark(measure)}${STAT[measure]}</h3>
      <p><b>${men}</b>${esc(menWho)}</p></div>`);
  const list = rows.length ? SIDES + rows.join('') : '<p class="none">Scores from before 2000 are not in our database yet.</p>';
  const note = data.recordsNote ? `<p class="none">${esc(data.recordsNote)}</p>` : '';
  return `<section class="mirror"><h2>The records</h2>${list}${note}</section>`;
}

function mostHTML(id) {
  const used = RANK.filter(kind => DATA[id].titles.some(title => title.kind === kind));
  const key = used.map(kind => `<span class="discs"><i class="${kind}"></i></span>${KIND[kind][1]}`).join(' ');
  return `<section class="mirror"><h2>Most titles</h2>${SIDES}
    <div class="row tops">${champion(id, 'women')}<i></i>${champion(id, 'men')}</div><p class="key">${key}</p></section>`;
}

function championsHTML(data) {
  const rows = data.titles.map(title =>
    `<div class="row year-row ${title.kind}"><p>${people(title.women)}</p><h3><b>${title.year}</b>${KIND[title.kind][1]}</h3>
      <p>${people(title.men)}</p></div>`);
  const note = data.note ? `<p class="none">${esc(data.note)}</p>` : '';
  return `<section class="mirror"><h2>Every champion</h2>${SIDES}${rows.join('')}${note}</section>`;
}

function dataHTML(era, k) {
  const data = DATA[era.id];
  const next = ERAS[(k + 1) % ERAS.length];
  const story = era.beats ? `<a href="/eras?era=${era.id}">Watch the story of this era</a>` : '';
  const label = k + 1 < ERAS.length ? 'Next' : 'Back to the first';
  return `${headerHTML(era, data.open)}${scoreHTML(data)}${changesHTML(era.id)}${recordsHTML(data)}${mostHTML(era.id)}
    ${championsHTML(data)}
    <section class="onward">${story}<a class="big" href="${dataAddress(next.id)}"><small>${label}</small>${esc(next.name)}</a></section>`;
}
