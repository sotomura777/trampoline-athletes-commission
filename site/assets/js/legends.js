// The golden cards of /legends. Reads /data/legends.json, where they arrive chosen and in order. The photos are added by photos.js.
import { flagIcon, make } from './preview/parts.js';
import { choose, once, whenSeen } from './world/scope.js';

const TITLES = { TRA: 'Individual trampoline · Olympic event', SYN: 'Synchronised pairs', DMT: 'Double mini', TUM: 'Tumbling' };
const APPARATUS = { TRA: 'sxtra', SYN: 'sxtra', DMT: 'sxdmt', TUM: 'sxtum' };
const TEAMS = { TRA: 'Trampoline teams', DMT: 'Double mini teams', TUM: 'Tumbling teams' };
const GENDERS = ['Women', 'Men', 'Mixed'];
const page = document.getElementById('v-lg');
const place = document.getElementById('sxlbody');
const load = once('/data/legends.json');

const drawing = (id) => document.getElementById(id).innerHTML;
const pageOf = (athlete) => `/athlete?id=${athlete.wg_id}`;

// the champions from before the official profiles have a card but no page
function linkOrText(athlete, className, ...inside) {
  if (!athlete.wg_id) return make('span', className, ...inside);
  const link = make('a', className, ...inside);
  link.href = pageOf(athlete);
  return link;
}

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
  const teams = card.teams && make('small', '', `${TEAMS[discipline]} ${card.teams.gold} · ${card.teams.silver} · ${card.teams.bronze}`);
  const link = linkOrText(athlete, 'sx-lc', make('span', 'rk', String(rank)), picture, make('b', '', athlete.last || athlete.first),
    make('small', '', ...[flagIcon(card.country), `${athlete.first} · ${card.from}–${card.to}`].filter(Boolean)), medals(card), teams);
  if (athlete.wg_id) link.dataset.lg = athlete.wg_id;
  return link;
}

function pair(card, rank, discipline) {
  const names = card.athletes.map((athlete) => linkOrText(athlete, '', athlete.last || athlete.first));
  return make('div', 'sx-lc pr', make('span', 'rk', String(rank)), make('span', 'in', figure(discipline), figure(discipline)),
    make('b', '', ...names),
    make('small', '', ...[flagIcon(card.country), `${card.country} · ${card.from}–${card.to}`].filter(Boolean)), medals(card));
}

// the first cards, and a button for the others
function row(discipline, gender, cards, first) {
  const card = discipline === 'SYN' ? pair : single;
  const draw = (legend, at) => card(legend, at + 1, discipline);
  const grid = make('div', 'sx-lw', ...cards.slice(0, first).map(draw));
  const parts = [make('div', 'sx-lh', `${TITLES[discipline]} · ${gender}`), grid];
  if (cards.length > first) {
    const more = make('button', 'btn ghost lg-more', `Show ${cards.length - first} more`);
    more.type = 'button';
    more.addEventListener('click', () => {
      grid.append(...cards.map(draw).slice(first));
      more.remove();
    });
    parts.push(more);
  }
  return parts;
}

if (page) {
  const tabs = [...page.querySelectorAll('#sxlch button')];
  const asked = new URLSearchParams(location.search).get('ld');
  let discipline = TITLES[asked] ? asked : 'TRA';
  const draw = async () => {
    const legends = await load();
    choose(tabs, tabs.find((tab) => tab.dataset.d === discipline));
    const groups = legends.disciplines[discipline];
    const genders = GENDERS.filter((gender) => groups[gender]);
    place.replaceChildren(...genders.flatMap((gender) => row(discipline, gender, groups[gender], legends.shown_first)));
  };
  tabs.forEach((tab) => tab.addEventListener('click', () => {
    discipline = tab.dataset.d;
    draw();
  }));
  whenSeen(page, draw);
}
