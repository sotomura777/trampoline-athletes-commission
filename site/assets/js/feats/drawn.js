// The strongest feats: a band of colour each, with a drawing made from the numbers of /data/feats.json, revealed by the scroll.
import { safe, words } from './words.js';
import { startDuel } from './duel.js';

const [INK, PAPER, RED, GOLD] = ['#0a0f3c', '#fffaf4', '#e60046', '#ffd34d'];
const count = (length, draw) => Array.from({ length }, (_, k) => draw(k)).join('');
const late = (steps) => `class="ft-in" style="--k:${steps}"`; // appears after the steps before it

// one triple somersault: three loops in the air
const TRIPLE = `<svg viewBox="0 0 74 22" aria-hidden="true"><path d="M2 19C10 19 20 17 20 9A7 7 0 1 0 8 13C14 20 38 20 42 9A7 7 0 1 0 30 13
  C36 20 60 20 64 9A7 7 0 1 0 52 13C56 19 66 19 72 19" fill="none" stroke="${INK}" stroke-width="2.6" stroke-linecap="round"/></svg>`;
const ladder = ({ steps }) => `<div class="ft-ladder">${steps.map(({ year, triples, name }, column) => `<div>
  <b ${late(column * 3 + triples)}>${triples}</b>${count(triples, (k) => `<div ${late(column * 3 + triples - k)}>${TRIPLE}</div>`)}
  <p>${year}</p><small>${safe(name)}</small></div>`).join('')}</div>`;

// a ruler of hundredths, from the first mark above the winner
function ruler({ places }) {
  const [step, start] = [80, 40];
  const top = Math.round(places[0].score * 100) + 1;
  const y = (score) => start + (top - Math.round(score * 100)) * step;
  const marks = count(8, (k) => `<path d="M0 ${start + k * step}H${k % 5 ? 34 : 60}" stroke="currentColor" stroke-width="3"/>`);
  const line = ({ name, score }, k) => {
    const colour = k ? 'currentColor' : GOLD;
    return `<g ${late((places.length - k) * 3)}><path d="M74 ${y(score)}H610" stroke="${colour}" stroke-width="${k ? 3 : 6}"/>
      <text class="ft-num" x="80" y="${y(score) - 10}" font-size="66" style="fill:${colour}">${score.toFixed(2)}</text>
      <text x="262" y="${y(score) - 14}" font-size="36">${safe(name)}</text></g>`;
  };
  return `<svg viewBox="0 0 620 620" role="img" aria-label="${places.map((place) => `${safe(place.name)} ${place.score}`).join(', ')}">
    <path d="M0 ${start}V${start + 7 * step}" stroke="currentColor" stroke-width="3"/>${marks}${places.map(line).join('')}</svg>`;
}

function titles({ people }) {
  const medal = (row) => (year, k) => `<span class="ft-medal ft-in" style="--k:${row * 2 + k}">${year}</span>`;
  return `<div class="ft-titles">${people.map(({ name, event, years: won }, row) => `<p><span>${safe(name)}<small>${event}</small></span>
    ${won.map(medal(row)).join('')}<span class="ft-medal ft-none">${won.length + 1}</span></p>`).join('')}</div>`;
}

const ordinal = (place) => `${place}${{ 1: 'st', 2: 'nd', 3: 'rd' }[place > 10 && place < 14 ? 0 : place % 10] || 'th'}`;
// the place in each round, from the worst line at the bottom to the first at the top
function climb({ rounds }) {
  const last = Math.max(...rounds.map(({ place }) => place));
  const x = (k) => 70 + (k * 510) / (rounds.length - 1);
  const y = (place) => 40 + ((place - 1) * 528) / (last - 1);
  const label = ({ round, place }, k) => {
    const final = k === rounds.length - 1;
    return `<g ${late(k * 10)}><circle cx="${x(k)}" cy="${y(place)}" r="13" fill="${RED}"/>
      <text class="ft-num" x="${x(k) + (final ? 0 : 26)}" y="${y(place) + (k ? 74 : 4)}" text-anchor="${final ? 'middle' : 'start'}"
        font-size="64">${ordinal(place)}</text><text x="${x(k)}" y="626" text-anchor="middle" font-size="27">${round}</text></g>`;
  };
  return `<svg viewBox="0 0 660 640" role="img" aria-label="${rounds.map(({ round, place }) => `${round}: ${ordinal(place)}`).join(', ')}">
    ${count(last, (k) => `<path d="M40 ${y(k + 1)}H610" stroke="currentColor" stroke-opacity=".17" stroke-width="2"/>`)}
    <path class="ft-path" pathLength="1" d="M${rounds.map(({ place }, k) => `${x(k)} ${y(place)}`).join('L')}" fill="none" stroke="${RED}"
      stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>${rounds.map(label).join('')}</svg>`;
}

const years = ({ people }) => `<div class="ft-years">${people.map(({ year, name, event }, k) => `<div ${late(k * 2)}><b>${year}</b>
  <strong>${safe(name)}</strong><span>${event}</span></div>`).join('')}</div>`;

const hops = ({ routines }) => `<div class="ft-hops" role="img" aria-label="${routines} routines, all completed">${count(routines, (k) => `
  <svg ${late(k / 2)} viewBox="0 0 40 34">
  <path d="M4 30C10 -4 30 -4 36 30" fill="none" stroke="${RED}" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M0 32H40" stroke="${INK}" stroke-width="2.5"/></svg>`)}</div>`;

const duel = ({ judges }) => `<canvas aria-hidden="true"></canvas><div class="ft-votes">${count(judges, (k) => `
  <button type="button" aria-label="Judge ${k + 1}: no card yet"></button>`)}</div>
  <p class="ft-hint">Touch a card to vote like the judges did.</p>`;

// [drawing, colour of the band, colour of the words, class]
const BANDS = {
  ladder: [ladder, '#bfe3ff', INK, ''], ruler: [ruler, '#c8003d', PAPER, 'ft-side'], duel: [duel, '#b9d2ff', INK, 'ft-duel'],
  titles: [titles, '#1a37c4', PAPER, 'ft-side'], climb: [climb, '#ffdca3', INK, 'ft-side'], years: [years, '#ffffff', INK, ''],
  hops: [hops, '#dfe6ff', INK, 'ft-side'],
};

export function drawFeats(root, drawn, byId) {
  root.innerHTML = drawn.map((feat) => {
    const [draw, ground, ink, look] = BANDS[feat.drawing];
    return `<article class="ft-band ${look}" style="--ft-ground:${ground};--ft-ink:${ink}"><div>${words(byId.get(feat.id))}</div>
      ${draw(feat)}</article>`;
  }).join('');
  const seen = new IntersectionObserver((entries) => entries.filter((entry) => entry.isIntersecting).forEach((entry) => {
    entry.target.classList.add('ft-seen');
    seen.unobserve(entry.target);
  }), { threshold: 0.25 });
  root.querySelectorAll('.ft-band').forEach((band) => seen.observe(band));
  const court = root.querySelector('.ft-duel');
  if (court) startDuel(court);
}
