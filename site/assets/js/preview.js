// One competition: /preview?id=<event_id>&event=<TRA-Men>&view=<before|after>&post=<wg_id>. 
// Reads /data/previews/index.json, /data/previews/<event_id>.json and /data/posts/<event_id>.json.
import { result } from './preview/after.js';
import { duels, favourites, groups, stories } from './preview/before.js';
import { flag, keyOf, make } from './preview/parts.js';
import { postMaker, readPosts } from './preview/posts.js';

const DISCIPLINES = { TRA: 'Trampoline', SYN: 'Synchronised', DMT: 'Double mini', TUM: 'Tumbling' };
const VIEWS = { before: 'Before the event', after: 'What happened' };
const byId = (id) => document.getElementById(id);
const page = byId('cp');
const asked = new URLSearchParams(location.search);
const chosen = { discipline: '', gender: '', view: asked.get('view') === 'after' ? 'after' : 'before' };
let preview = null;
let posts = null;
let me = asked.get('post') || '';
let competitions = [];

function dates(start, end) {
  const day = (iso, options) => new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-GB', { timeZone: 'UTC', ...options });
  const whole = { day: 'numeric', month: 'long', year: 'numeric' };
  if (!end || end === start) return day(start, whole);
  const sameMonth = start.slice(0, 7) === end.slice(0, 7);
  if (sameMonth) return `${day(start, { day: 'numeric' })}–${day(end, whole)}`;
  return `${day(start, { day: 'numeric', month: 'long' })} to ${day(end, whole)}`;
}

function heading() {
  const { event, entered, source, updated } = preview;
  const { name, city } = competitions.find(({ event_id: id }) => id === event.event_id);
  byId('cp-title').replaceChildren(name, document.createElement('br'), city);
  const facts = `${dates(event.start, event.end)}. ${entered.athletes} athletes from ${entered.countries} countries.`;
  byId('cp-facts').replaceChildren(facts, document.createElement('br'), flag(event.host));
  const link = make('a', '', 'Official list of names');
  link.href = source.url;
  link.rel = 'noopener';
  byId('cp-source').replaceChildren(link, `, World Gymnastics, read on ${dates(updated)}.`);
  document.title = `${name} ${city} · European Trampoline Athletes' Group`;
}

function buttons(holder, options, current, className, choose) {
  holder.replaceChildren(...options.map(([value, label]) => {
    const button = make('button', `${className}${value === current ? ' on' : ''}`, label);
    button.type = 'button';
    button.setAttribute('aria-pressed', value === current);
    button.addEventListener('click', () => {
      choose(value);
      draw();
      [...holder.children].find((other) => other.textContent === label).focus();
    });
    return button;
  }));
}

function choices() {
  const disciplines = [...new Set(preview.events.map(({ discipline }) => discipline))];
  const gendersOf = (discipline) => preview.events.filter((block) => block.discipline === discipline).map(({ gender }) => gender);
  if (!gendersOf(chosen.discipline).includes(chosen.gender)) [chosen.gender] = gendersOf(chosen.discipline);
  buttons(byId('cp-disciplines'), disciplines.map((code) => [code, DISCIPLINES[code]]), chosen.discipline, 'chip2',
    (value) => { chosen.discipline = value; });
  buttons(byId('cp-genders'), gendersOf(chosen.discipline).map((gender) => [gender, gender]), chosen.gender, 'chip2',
    (value) => { chosen.gender = value; });
}

function draw() {
  choices();
  const block = preview.events.find(({ discipline, gender }) => discipline === chosen.discipline && gender === chosen.gender);
  const after = chosen.view === 'after' && block.result;
  byId('cp-when').hidden = !block.result;
  buttons(byId('cp-when'), Object.entries(VIEWS), after ? 'after' : 'before', '', (value) => { chosen.view = value; });
  const rivals = new Map(block.entries.map((rival) => [keyOf(rival.wg_ids), rival]));
  const expected = new Map(block.expected_final.map((ids) => [keyOf(ids), 'expected final']));
  const finalists = after ? block.result.finalists : [];
  const reached = new Map(finalists.map(({ wg_ids: ids, place }) => [keyOf(ids), `final, ${place}`]));
  const choose = (id) => {
    me = id;
    keepAddress(block, after);
  };
  const parts = after
    ? [result(block), postMaker(posts, block, me, choose),
      groups(block, rivals, reached, { text: 'In bold, who reached the final and the place there.' })]
    : [favourites(block, rivals), groups(block, rivals, expected, { before: true, text: 'In bold, the expected finalists.' }),
      duels(block, rivals), stories(block)];
  byId('cp-body').replaceChildren(...parts.filter(Boolean));
  page.classList.toggle('tumbling', block.discipline === 'TUM');
  keepAddress(block, after);
}

// the address always opens what is on the page, with the athlete who was chosen
function keepAddress(block, after) {
  const event = `${block.discipline}-${block.gender}`;
  const address = new URLSearchParams({ id: preview.event.event_id, event, view: after ? 'after' : 'before' });
  if (after && me) address.set('post', me);
  history.replaceState(null, '', `${location.pathname}?${address}`);
}

// the next competition, or the last one when none is ahead. The list comes with the latest first.
function nextCompetition() {
  const today = new Date().toISOString().slice(0, 10);
  const ahead = competitions.filter(({ start, end }) => (end || start) >= today);
  return (ahead.at(-1) || competitions[0]).event_id;
}

async function read(name) {
  const answer = await fetch(`/data/previews/${name}.json`);
  if (!answer.ok) throw new Error(`${name}: ${answer.status}`);
  return answer.json();
}

async function open(eventId) {
  [preview, posts] = await Promise.all([read(eventId), readPosts(eventId)]);
  const wanted = (asked.get('event') || '').split('-');
  const [discipline, gender] = chosen.discipline ? [chosen.discipline, chosen.gender] : wanted;
  const first = preview.events.find((block) => block.discipline === discipline && block.gender === gender) || preview.events[0];
  Object.assign(chosen, { discipline: first.discipline, gender: first.gender });
  heading();
  draw();
}

function failed() {
  byId('cp-body').replaceChildren(make('p', 'cp-note', 'This preview could not be opened. Try again in a moment.'));
}

async function start() {
  competitions = await read('index');
  const wanted = competitions.find(({ event_id: id }) => String(id) === asked.get('id'));
  const picker = byId('cp-competition');
  const label = ({ name, city, start: day }) => `${name} ${city}, ${day.slice(0, 4)}`;
  picker.append(...competitions.map((competition) => new Option(label(competition), competition.event_id)));
  picker.value = wanted ? wanted.event_id : nextCompetition();
  picker.addEventListener('change', () => open(picker.value).catch(failed));
  await open(picker.value);
}

start().catch(failed);
