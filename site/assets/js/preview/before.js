// What is known before the competition: favourites, duels, groups and stories.
import { bigName, flag, keyOf, lastPlaces, make, section } from './parts.js';

const WIDE = matchMedia('(min-width: 901px)');
const STORY_NAMES = { streak: 'On a run', last_winner: 'Won here before', return: 'Back again', home: 'At home' };

function groupLabel(rival) {
  return rival.group ? make('span', 'cp-in', `Group ${rival.group}`) : null;
}

function formOf(rival) {
  return make('p', 'cp-form', make('b', '', rival.form.toFixed(1)), make('small', '', 'form'));
}

function leader(rival, text) {
  return make('article', 'cp-lead',
    make('p', 'cp-tag', 'Best form'),
    make('div', 'cp-meta', flag(rival.country), groupLabel(rival)),
    make('h3', '', bigName(rival.name)),
    make('p', 'cp-text', text),
    make('div', 'cp-foot', lastPlaces(rival, true), formOf(rival)));
}

function chaser(rival, text, place) {
  return make('li', '',
    make('i', '', String(place)),
    make('div', 'cp-who', make('div', 'cp-meta', flag(rival.country), groupLabel(rival)), make('h3', '', bigName(rival.name)),
      make('p', 'cp-text', text)),
    lastPlaces(rival, false),
    formOf(rival));
}

export function favourites(block, rivals) {
  const [first, ...others] = block.favourites;
  if (!first) return null;
  const rivalOf = (favourite) => rivals.get(keyOf(favourite.wg_ids));
  const chasing = make('ol', 'cp-chase', ...others.map((favourite, index) => chaser(rivalOf(favourite), favourite.text, index + 2)));
  const stage = make('div', 'cp-stage', leader(rivalOf(first), first.text), chasing);
  const rest = block.expected_final.slice(block.favourites.length).map((ids) => rivals.get(keyOf(ids)).name);
  if (rest.length) stage.append(make('p', 'cp-rest', make('b', '', 'Also expected in the final: '), `${rest.join(', ')}.`));
  return section('Who arrives in form', 'The favourites', stage);
}

function corner(name, rival, side) {
  return make('div', `wr-co ${side}`, make('p', 'wr-fl', flag(rival.country)), make('h4', '', bigName(name)));
}

// wins have no decimals, the form index has one and a score has two
function decimals(label) {
  if (label.startsWith('Finished')) return 0;
  return label.startsWith('Best') ? 2 : 1;
}

function comparison({ label, values: [left, right] }) {
  const value = (own, other) => make('b', own > other ? 'w' : '', own.toFixed(decimals(label)));
  return make('li', '', value(left, right), make('span', '', label), value(right, left));
}

function duel(found, rivals, colour) {
  const [left, right] = found.sides.map((ids) => rivals.get(keyOf(ids)));
  const versus = make('div', 'wr-vsb', make('b', '', 'VS'));
  return make('article', `wr-vx cp-duel ${colour}`,
    make('div', 'wr-ring', corner(found.names[0], left, ''), versus, corner(found.names[1], right, 'r')),
    make('ul', 'wr-tp', ...found.compared.map(comparison)),
    make('p', 'cp-text', found.text));
}

export function duels(block, rivals) {
  if (!block.duels.length) return null;
  const title = block.duels.length > 1 ? 'The closest duels' : 'The closest duel';
  const colour = block.discipline === 'TUM' ? 'tum' : '';
  return section('Head to head', title, make('div', 'cp-duels', ...block.duels.map((found) => duel(found, rivals, colour))));
}

function group({ group: number, order }, rivals, marks) {
  const marked = order.filter((ids) => marks.has(keyOf(ids)));
  const rows = order.map((ids) => {
    const rival = rivals.get(keyOf(ids));
    const mark = marks.get(keyOf(ids));
    return make('li', mark ? 'marked' : '', flag(rival.country), make('span', '', rival.name), mark ? make('em', '', mark) : null);
  });
  const names = marked.map((ids) => rivals.get(keyOf(ids)).name).join(', ');
  const title = make('summary', '', make('h3', '', `Group ${number}`), make('p', '', names));
  const box = make('details', 'cp-group', title, make('ol', '', ...rows));
  box.open = WIDE.matches;
  return box;
}

// marks: what to write next to a name, by competitor
export function groups(block, rivals, marks, legend) {
  if (!block.groups.length) return null;
  const story = block.storylines.find(({ kind }) => kind === 'group');
  return section('Qualification, in starting order', 'Who jumps with whom',
    make('p', 'cp-note', story && legend.before ? `${story.text} ` : '', legend.text),
    make('div', 'cp-groups', ...block.groups.map((found) => group(found, rivals, marks))));
}

export function stories(block) {
  const told = block.storylines.filter(({ kind }) => STORY_NAMES[kind]);
  if (!told.length) return null;
  return section('Before it starts', 'Worth knowing',
    make('ul', 'cp-stories', ...told.map(({ kind, text }) => make('li', '', make('h3', '', STORY_NAMES[kind]), make('p', '', text)))));
}
