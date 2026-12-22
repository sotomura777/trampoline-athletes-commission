// The medals and the athletes of one country, on /countries. Reads /data/country_medals.json and, for a federation outside Europe,
// /data/world/country_medals.json.
// The page (generator/prototype/site_data.py) writes the empty places, #comedals and #coathletes, each time a country is chosen.
import { hasFlag, make } from './preview/parts.js';
import { once } from './world/scope.js';

const DISCIPLINES = { TRA: 'Trampoline individual', SYN: 'Synchronised', DMT: 'Double mini', TUM: 'Tumbling', TEAM: 'Team events' };
const MEDALS = [['gold', 'Gold', 'g', 'p1'], ['silver', 'Silver', 's', 'p2'], ['bronze', 'Bronze', 'b', 'p3']];
const NONE = { gold: 0, silver: 0, bronze: 0 };
const body = document.getElementById('cobody');
const load = once('/data/country_medals.json');
const loadWorld = once('/data/world/country_medals.json');

function tag(discipline) {
  return make('span', `tg ${discipline === 'TEAM' ? 'all' : discipline.toLowerCase()}`, discipline);
}

function flagOnly(country) {
  const holder = make('span', 'bf');
  holder.innerHTML = '<svg class="flg" aria-hidden="true"><use></use></svg>';
  holder.querySelector('use').setAttribute('href', `/assets/img/flags.svg#fl-${country}`);
  return holder;
}

function medalCell(count) {
  const cell = make('td', 'n');
  MEDALS.forEach(([key, , , place]) => cell.append(make('span', `pod ${place}`, String(count[key])), ' '));
  return cell;
}

function table(headings, rows) {
  const head = make('tr', '', ...headings.map(([text, number]) => make('th', number ? 'n' : '', text)));
  return make('table', '', make('thead', '', head), make('tbody', '', ...rows));
}

function badge(country, name, found) {
  const words = make('div', 'a-id', make('h3', '', name),
    make('small', '', `${found.athletes} athletes with results · ${found.finals} senior finals`));
  const medals = MEDALS.map(([key, label, look]) => make('span', `bdg ${look}`, make('b', '', `${found.total[key]}×`), label));
  const symbol = hasFlag(country) ? flagOnly(country) : null;
  return make('div', 'a-left', make('div', 'axbib', make('i'), make('i'), symbol, make('b', '', country)), words,
    make('div', 'bdgs', ...medals));
}

function byDiscipline(medals, oneSource) {
  const rows = Object.entries(DISCIPLINES).map(([code, name]) => {
    const label = make('td', '', tag(code), ` ${name}`);
    if (code === 'TRA') label.append(' ', make('em', '', 'Olympic event'));
    const count = medals[code] || {};
    return make('tr', code === 'TRA' ? 'olyrow' : '', label, medalCell(count.Women || NONE), medalCell(count.Men || NONE));
  });
  const box = make('div', 'axtb', make('h3', '', 'Medals by discipline'), table([['Discipline'], ['Women', true], ['Men', true]], rows));
  box.style.margin = 0;
  const mixed = medals.SYN && medals.SYN.Mixed;
  if (mixed) {
    const text = `Mixed synchronised: ${mixed.gold} / ${mixed.silver} / ${mixed.bronze} (gold / silver / bronze).`;
    box.append(make('p', 'axnone', text));
  }
  if (oneSource) box.append(make('p', 'axnone', `Medals from old results known from one source only: ${oneSource}.`));
  return box;
}

function athleteRow(athlete) {
  const name = make('a', '', make('b', '', athlete.name));
  name.href = `/athlete?id=${athlete.wg_id}`;
  const facts = make('small', '', `${athlete.gender}${athlete.born ? ` · born ${athlete.born}` : ''}`);
  const disciplines = make('td');
  athlete.disciplines.forEach((code) => disciplines.append(tag(code), ' '));
  return make('tr', '', make('td', '', name, facts), disciplines, make('td', 'n', String(athlete.finals)), medalCell(athlete));
}

function athletes(found) {
  const headings = [['Athlete'], ['Disciplines'], ['Senior finals', true], ['Medals', true]];
  const box = make('div', 'axtb', make('h3', '', 'Athletes'), make('div', 'axscroll', table(headings, found.best.map(athleteRow))));
  if (found.athletes > found.best.length) {
    box.append(make('p', 'axnone', `Showing the ${found.best.length} athletes with most medals, of ${found.athletes}.`));
  }
  return box;
}

function listTheWorld(list, names) {
  if (list.querySelector('optgroup')) return;
  const group = make('optgroup', '', ...Object.entries(names).map(([code, name]) => new Option(`${code} · ${name}`, code)));
  group.label = 'Outside Europe';
  list.append(group);
}

// the page lists the European countries of the athletes of today: a former country, with medals of its own, is added here
function listEveryCountry(countries, elsewhere) {
  const list = document.getElementById('cosel');
  Object.entries(countries).forEach(([code, { name }]) => {
    if ([...list.options].some((option) => option.value === code)) return;
    const option = new Option(`${code} · ${name}`, code);
    list.insertBefore(option, [...list.options].find((other) => other.value > code) || null);
  });
  listTheWorld(list, elsewhere);
}

async function draw() {
  const place = document.getElementById('comedals');
  if (!place || place.childElementCount) return;
  const { country } = place.dataset;
  const { countries, elsewhere } = await load();
  const found = countries[country] || (elsewhere[country] && (await loadWorld()).countries[country]);
  if (!place.isConnected || place.childElementCount || !found) return;
  listEveryCountry(countries, elsewhere);
  document.getElementById('cosel').value = country;
  place.append(make('div', 'cogrid', badge(country, found.name, found), byDiscipline(found.medals, found.one_source)));
  document.getElementById('coathletes').append(athletes(found));
}

if (body) {
  // the file is only downloaded when the page is on the screen
  let seen = false;
  new IntersectionObserver((entries, observer) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    seen = true;
    draw();
  }, { rootMargin: '600px' }).observe(body);
  new MutationObserver(() => seen && draw()).observe(body, { childList: true });
}
