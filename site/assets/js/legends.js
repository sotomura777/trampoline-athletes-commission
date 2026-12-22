// The golden cards of /legends. Reads /data/legends.json, where they arrive chosen and in order. The photos are added by photos.js.
import { flagIcon, make } from './preview/parts.js';
import { choose, once, withScope } from './world/scope.js';

const TITLES = { TRA: 'Individual trampoline · Olympic event', SYN: 'Synchronised pairs', DMT: 'Double mini', TUM: 'Tumbling' };
const APPARATUS = { TRA: 'sxtra', SYN: 'sxtra', DMT: 'sxdmt', TUM: 'sxtum' };
const GENDERS = ['Women', 'Men', 'Mixed'];
const page = document.getElementById('v-lg');
const place = document.getElementById('sxlbody');
const load = once('/data/legends.json');

const drawing = (id) => document.getElementById(id).innerHTML;
const pageOf = (athlete) => `/athlete?id=${athlete.wg_id}`;

function figure(discipline) {
  const holder = make('span');
  holder.innerHTML = drawing('sxfig') + drawing(APPARATUS[discipline]);
  return holder;
}

function medals(card) {
  const counts = [['g', card.gold], ['s', card.silver], ['b', card.bronze]];
  return make('span', 'm', ...counts.map(([look, count]) => make('i', look, String(count))),
    make('em', '', `${card.finals} final${card.finals === 1 ? '' : 's'}`));
}

function single(card, rank, discipline) {
  const [athlete] = card.athletes;
  const picture = figure(discipline);
  picture.className = 'in';
  const teams = card.teams && make('small', '', `Trampoline teams ${card.teams.gold} · ${card.teams.silver} · ${card.teams.bronze}`);
  const link = make('a', 'sx-lc', make('span', 'rk', String(rank)), picture, make('b', '', athlete.last || athlete.first),
    make('small', '', ...[flagIcon(card.country), `${athlete.first} · ${card.from}–${card.to}`].filter(Boolean)), medals(card), teams);
  link.href = pageOf(athlete);
  link.dataset.lg = athlete.wg_id;
  return link;
}

function pair(card, rank, discipline) {
  const names = card.athletes.map((athlete) => {
    const link = make('a', '', athlete.last || athlete.first);
    link.href = pageOf(athlete);
    return link;
  });
  return make('div', 'sx-lc pr', make('span', 'rk', String(rank)), make('span', 'in', figure(discipline), figure(discipline)),
    make('b', '', ...names),
    make('small', '', ...[flagIcon(card.country), `${card.country} · ${card.from}–${card.to}`].filter(Boolean)), medals(card));
}

function row(discipline, gender, cards) {
  const card = discipline === 'SYN' ? pair : single;
  return [make('div', 'sx-lh', `${TITLES[discipline]} · ${gender}`),
    make('div', 'sx-lw', ...cards.map((legend, at) => card(legend, at + 1, discipline)))];
}

if (page) {
  const tabs = [...page.querySelectorAll('#sxlch button')];
  const asked = new URLSearchParams(location.search).get('ld');
  let discipline = TITLES[asked] ? asked : 'TRA';
  let state = null;
  const draw = async () => {
    const legends = await load();
    choose(tabs, tabs.find((tab) => tab.dataset.d === discipline));
    const groups = legends[state.scope][discipline];
    place.replaceChildren(...GENDERS.filter((gender) => groups[gender]).flatMap((gender) => row(discipline, gender, groups[gender])));
  };
  tabs.forEach((tab) => tab.addEventListener('click', () => {
    discipline = tab.dataset.d;
    draw();
  }));
  state = withScope(page, draw);
}
