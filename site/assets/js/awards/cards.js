// The athlete on the apparatus of the event: a place of the ballot, full or empty, and a place of a team.
import { flagIcon, make } from '../preview/parts.js';

const APPARATUS = { TRA: 'trampoline', SYN: 'trampoline', DMT: 'double-mini', TUM: 'tumbling' };
const photos = await (await fetch('/data/photos.json')).json();
const portraitOf = (athlete) => photos[athlete?.wg_id]?.portrait;

function image(className, attributes) {
  return Object.assign(make('img', className), { alt: '', ...attributes });
}

function figure(athlete, code) {
  const photo = portraitOf(athlete);
  if (photo) return make('span', 'ae-athlete', image('ae-photo', { src: photo.src, width: photo.width, height: photo.height }));
  const drawing = athlete && document.getElementById('ae-drawing').content.cloneNode(true);
  return make('span', 'ae-athlete', drawing, image('ae-apparatus', { src: `/assets/img/apparatus/${APPARATUS[code]}.svg` }));
}

export const fullName = (nominee) => nominee.athletes.map((athlete) => `${athlete.first} ${athlete.last}`).join(' & ');

export function names(nominee) {
  return nominee.athletes.map((athlete) => make('span', 'ae-name', make('small', '', athlete.first), ' ', make('b', '', athlete.last)));
}

function picture(athletes, code) {
  return make('div', `ae-picture ae-${code.toLowerCase()}`, ...athletes.map((athlete) => figure(athlete, code)));
}

// nominee: null for a place still empty
export function ballotPlace(nominee, code, number) {
  const people = nominee?.athletes ?? (code === 'SYN' ? [null, null] : [null]);
  const words = nominee ? names(nominee) : [make('span', 'ae-empty', `Place ${number}`)];
  return make('li', `ae-card${people.length > 1 ? ' ae-pair' : ''}${nominee ? '' : ' ae-free'}`,
    picture(people, code), make('div', 'ae-names', ...words));
}

export function teamPlace(nominee, code) {
  const links = names(nominee).map((name, at) => {
    const link = make('a', 'ae-link', name);
    link.href = `/athlete?id=${nominee.athletes[at].wg_id}`;
    return link;
  });
  return make('li', `ae-card${links.length > 1 ? ' ae-pair' : ''}`, picture(nominee.athletes, code), make('div', 'ae-names', ...links),
    make('p', 'ae-country', flagIcon(nominee.country), nominee.country),
    make('ul', 'ae-honours', ...nominee.honours.map((honour) => make('li', '', honour))));
}

// the licence of the photos asks for the name of the author beside them
export function credits(nominees) {
  const shown = new Map(nominees.flatMap((nominee) => nominee.athletes).filter(portraitOf).map((athlete) => [athlete.wg_id, athlete]));
  return [...shown.values()].flatMap((athlete) => {
    const { credit } = portraitOf(athlete);
    const author = make(credit.source ? 'a' : 'span', '', credit.author);
    if (credit.source) author.href = credit.source;
    return [`Photo of ${athlete.first} ${athlete.last}: `, author, credit.licence ? `, ${credit.licence}, edited. ` : '. '];
  });
}
