// The page /awards: the All-Europe Teams. Reads /data/all_europe.json, where the athletes arrive already chosen.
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
    make('div', 'ae-picture', make('span', 'ae-gender', place.gender), ...place.athletes.map((athlete) => picture(athlete, code))),
    make('div', 'ae-names', ...place.athletes.map(nameLink)),
    make('p', 'ae-country', flagIcon(place.country), `${place.country} · ${place.points} points`),
    make('ul', 'ae-honours', ...place.honours.map((honour) => make('li', '', honour))));
}

function disciplineBlock(discipline) {
  const block = make('section', `ae-discipline ae-${discipline.code.toLowerCase()}`, make('h3', '', discipline.name),
    make('ul', 'ae-cards', ...discipline.places.map((place) => placeCard(place, discipline.code))));
  block.style.setProperty('--places', discipline.places.length);
  return block;
}

// the licence of the photos asks for the name of the author beside them
function credits(team) {
  const athletes = team.disciplines.flatMap((discipline) => discipline.places.flatMap((place) => place.athletes));
  const shown = new Map(athletes.filter(({ wg_id: id }) => photos[id]?.portrait).map((athlete) => [athlete.wg_id, athlete]));
  return [...shown.values()].flatMap((athlete) => {
    const { credit } = photos[athlete.wg_id].portrait;
    const author = make(credit.source ? 'a' : 'span', '', credit.author);
    if (credit.source) author.href = credit.source;
    return [`Photo of ${athlete.first} ${athlete.last}: `, author, credit.licence ? `, ${credit.licence}, edited. ` : '. '];
  });
}

function show(team) {
  byId('ae-name').textContent = team.name;
  byId('ae-places').replaceChildren(...team.disciplines.map(disciplineBlock));
  byId('ae-credits').replaceChildren(...credits(team));
  [...byId('ae-tabs').children].forEach((tab) => tab.setAttribute('aria-pressed', String(tab.textContent === team.name)));
}

byId('ae-season').textContent = data.season;
byId('ae-tabs').append(...data.teams.map((team) => {
  const tab = make('button', '', team.name);
  tab.type = 'button';
  tab.addEventListener('click', () => show(team));
  return tab;
}));
show(data.teams[0]);
