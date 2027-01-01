// The page /awards: the All-Europe Teams. Reads /data/all_europe.json, where the athletes arrive chosen and in order.
import { flagIcon, make } from './preview/parts.js';

const APPARATUS = { TRA: 'trampoline', SYN: 'trampoline', DMT: 'double-mini', TUM: 'tumbling' };
const [data, photos] = await Promise.all(['all_europe', 'photos'].map(async (name) => (await fetch(`/data/${name}.json`)).json()));
const byId = (id) => document.getElementById(id);

function picture(athlete, code) {
  const photo = photos[athlete.wg_id]?.portrait;
  if (photo) {
    const image = make('img', 'ae-photo');
    Object.assign(image, { src: photo.src, width: photo.width, height: photo.height, alt: '' });
    return make('span', 'ae-athlete', image);
  }
  const apparatus = make('img', 'ae-apparatus');
  Object.assign(apparatus, { src: `/assets/img/apparatus/${APPARATUS[code]}.svg`, alt: '' });
  return make('span', 'ae-athlete', byId('ae-drawing').content.cloneNode(true), apparatus);
}

function nameLink(athlete) {
  const link = make('a', 'ae-name', make('small', '', athlete.first), ' ', make('b', '', athlete.last));
  link.href = `/athlete?id=${athlete.wg_id}`;
  return link;
}

function placeCard(place, code) {
  const pair = place.athletes.length > 1;
  return make('li', pair ? 'ae-card ae-pair' : 'ae-card',
    make('div', 'ae-picture', ...place.athletes.map((athlete) => picture(athlete, code))),
    make('div', 'ae-names', ...place.athletes.map(nameLink)),
    make('p', 'ae-country', flagIcon(place.country), `${place.country} · ${place.points} points`),
    make('ul', 'ae-honours', ...place.honours.map((honour) => make('li', '', honour))));
}

function eventBlock(event, code) {
  return make('section', `ae-event ae-${code.toLowerCase()}`, make('h3', '', event.gender),
    make('ul', 'ae-cards', ...event.places.map((place) => placeCard(place, code))));
}

// the licence of the photos asks for the name of the author beside them
function credits(discipline) {
  const athletes = discipline.events.flatMap((event) => event.places.flatMap((place) => place.athletes));
  const shown = new Map(athletes.filter(({ wg_id: id }) => photos[id]?.portrait).map((athlete) => [athlete.wg_id, athlete]));
  return [...shown.values()].flatMap((athlete) => {
    const { credit } = photos[athlete.wg_id].portrait;
    const author = make(credit.source ? 'a' : 'span', '', credit.author);
    if (credit.source) author.href = credit.source;
    return [`Photo of ${athlete.first} ${athlete.last}: `, author, credit.licence ? `, ${credit.licence}, edited. ` : '. '];
  });
}

const chosen = { team: 0, discipline: 0 };

function press(tabs, at) {
  [...tabs.children].forEach((tab, place) => tab.setAttribute('aria-pressed', String(place === at)));
}

function show() {
  const team = data.teams[chosen.team];
  const discipline = team.disciplines[chosen.discipline];
  byId('ae-name').textContent = team.name;
  byId('ae-places').replaceChildren(...discipline.events.map((event) => eventBlock(event, discipline.code)));
  byId('ae-credits').replaceChildren(...credits(discipline));
  press(byId('ae-tabs'), chosen.team);
  press(byId('ae-disciplines'), chosen.discipline);
}

function addTabs(holder, kind, options) {
  holder.append(...options.map((option, at) => {
    const tab = make('button', '', option.name);
    tab.type = 'button';
    tab.addEventListener('click', () => {
      chosen[kind] = at;
      show();
    });
    return tab;
  }));
}

byId('ae-season').textContent = data.season;
addTabs(byId('ae-tabs'), 'team', data.teams);
addTabs(byId('ae-disciplines'), 'discipline', data.teams[0].disciplines);
show();
