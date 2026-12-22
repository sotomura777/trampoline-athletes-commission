// One competition: /competition?id=<event_id>&event=<TRA-Men>&view=<before|after>. Reads /data/previews/<event_id>.json.
import { result } from './competition/after.js';
import { duels, favourites, groups, stories } from './competition/before.js';
import { flag, keyOf, make } from './competition/parts.js';

const DISCIPLINES = { TRA: 'Trampoline', SYN: 'Synchronised', DMT: 'Double mini', TUM: 'Tumbling' };
const VIEWS = { before: 'Before the event', after: 'What happened' };
const byId = (id) => document.getElementById(id);
const page = byId('cp');
const asked = new URLSearchParams(location.search);
const eventId = /^\d+$/.test(asked.get('id') || '') ? asked.get('id') : page.dataset.event;
const chosen = { discipline: '', gender: '', view: asked.get('view') === 'after' ? 'after' : 'before' };
let preview = null;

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
  const city = event.city.charAt(0) + event.city.slice(1).toLowerCase();
  const name = event.title.includes('World Cup') ? 'World Cup' : 'World Championships';
  byId('cp-title').replaceChildren(name, document.createElement('br'), city);
  const facts = `${dates(event.start, event.end)}. ${entered.athletes} athletes from ${entered.countries} countries.`;
  byId('cp-facts').replaceChildren(facts, document.createElement('br'), flag(event.host));
  const link = make('a', '', 'Official list of names');
  link.href = source.url;
  link.rel = 'noopener';
  byId('cp-source').replaceChildren(link, `, World Gymnastics, read on ${dates(updated)}.`);
  document.title = `${name} ${city} · Trampoline Athletes' Commission`;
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
  const reached = new Map(after ? block.result.finalists.map(({ wg_ids: ids, place }) => [keyOf(ids), `final, ${place}`]) : []);
  const parts = after
    ? [result(block), groups(block, rivals, reached, { text: 'In bold, who reached the final and the place there.' })]
    : [favourites(block, rivals), groups(block, rivals, expected, { before: true, text: 'In bold, the expected finalists.' }),
      duels(block, rivals), stories(block)];
  byId('cp-body').replaceChildren(...parts.filter(Boolean));
  page.classList.toggle('tumbling', block.discipline === 'TUM');
  const address = new URLSearchParams({ id: eventId, event: `${chosen.discipline}-${chosen.gender}`, view: after ? 'after' : 'before' });
  history.replaceState(null, '', `${location.pathname}?${address}`);
}

async function start() {
  const answer = await fetch(`/data/previews/${eventId}.json`);
  if (!answer.ok) {
    byId('cp-body').replaceChildren(make('p', 'cp-note', 'There is no preview for this competition yet.'));
    return;
  }
  preview = await answer.json();
  const [discipline, gender] = (asked.get('event') || '').split('-');
  const first = preview.events.find((block) => block.discipline === discipline && block.gender === gender) || preview.events[0];
  Object.assign(chosen, { discipline: first.discipline, gender: first.gender });
  heading();
  draw();
}

start();
