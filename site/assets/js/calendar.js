// /calendar: the competitions to come, then one season at a time. Reads /data/calendar.json, already in order.
import { flagIcon, make } from './preview/parts.js';
import { choose, once, whenSeen } from './world/scope.js';

const page = document.getElementById('v-cal');
const load = once('/data/calendar.json');
const OFFICIAL = 'https://www.gymnastics.sport/site/events/detail.php?id=';
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const RECENT_SEASONS = 8;
const DAY = 24 * 60 * 60 * 1000;

function dayOf(text) {
  const [year, month, day] = text.split('-').map(Number);
  return { year, month: MONTHS[month - 1], day, time: Date.UTC(year, month - 1, day) };
}

function dates({ start, end }) {
  const first = dayOf(start);
  const last = dayOf(end);
  if (start === end) return `${first.day} ${first.month} ${first.year}`;
  if (first.month === last.month) return `${first.day}–${last.day} ${last.month} ${last.year}`;
  return `${first.day} ${first.month} – ${last.day} ${last.month} ${last.year}`;
}

function today() {
  const now = new Date();
  return Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
}

function when(competition) {
  const days = Math.round((dayOf(competition.start).time - today()) / DAY);
  if (days <= 0) return 'Under way';
  return days === 1 ? 'Tomorrow' : `In ${days} days`;
}

function name(competition) {
  if (!competition.event_id) return make('b', '', competition.name);
  const link = make('a', '', competition.name);
  link.href = OFFICIAL + competition.event_id;
  link.target = '_blank';
  link.rel = 'noopener';
  return make('b', '', link);
}

const tags = (competition) => make('div', 'mxtg', ...competition.disciplines.map((code) => make('span', `tg ${code.toLowerCase()}`, code)));
const flag = (competition) => make('span', 'mxfl', competition.country && flagIcon(competition.country));
const place = (competition) => [competition.city, competition.country].filter(Boolean).join(' · ');
const label = (text) => make('em', 'cal-label', text);

function coming(competition) {
  const first = dayOf(competition.start);
  return make('div', 'mxev cal-next',
    make('span', 'dbib', make('small', '', first.month), make('b', '', String(first.day))),
    make('div', 'mxen', name(competition),
      make('small', '', flagIcon(competition.country), `${place(competition)} · ${dates(competition)}`),
      competition.olympic_qualifier ? label('Olympic qualifier') : null,
      competition.confirmed ? null : label('Still to be approved')),
    tags(competition), make('span', 'mxna', when(competition)));
}

function past(competition) {
  const several = competition.levels.length > 1 ? ` · ${competition.levels.join(', ')}` : '';
  return make('div', 'mxev', flag(competition),
    make('div', 'mxen', name(competition), make('small', '', `${place(competition)} · ${dates(competition)}${several}`),
      competition.smaller ? label('Smaller competition') : null),
    tags(competition), make('span', 'mxna', make('b', '', String(competition.athletes)), ' athletes in our data'));
}

const counted = (list) => `${list.length} ${list.length === 1 ? 'competition' : 'competitions'}`;

function group({ name: title, competitions }) {
  return make('div', 'mxlv', make('h3', '', title, make('small', '', counted(competitions))), ...competitions.map(past));
}

function drawComing(competitions) {
  const next = competitions.filter((competition) => dayOf(competition.end).time >= today());
  const years = [...new Set(next.map((competition) => competition.start.slice(0, 4)))];
  const seasons = years.map((year) => next.filter((competition) => competition.start.startsWith(year)));
  const later = seasons.slice(1).map((season, index) => make('details', 'cal-later',
    make('summary', '', `${years[index + 1]} season · ${counted(season)}`), ...season.map(coming)));
  document.getElementById('cal-next').replaceChildren(...(seasons[0] || []).map(coming), ...later);
}

function drawSeasons(seasons) {
  const draw = (season) => document.getElementById('cal-season').replaceChildren(...season.groups.map(group));
  const recent = seasons.slice(0, RECENT_SEASONS);
  const buttons = recent.map((season) => make('button', 'ybib', make('small', '', 'Season'), make('b', '', String(season.year))));
  const older = make('select', 'cal-older', new Option('Earlier seasons', ''),
    ...seasons.slice(RECENT_SEASONS).map((season) => new Option(season.year, season.year)));
  older.setAttribute('aria-label', 'Earlier seasons');
  buttons.forEach((button, index) => {
    button.type = 'button';
    button.addEventListener('click', () => {
      choose(buttons, button);
      older.value = '';
      draw(recent[index]);
    });
  });
  older.addEventListener('change', () => {
    const season = seasons.find((one) => String(one.year) === older.value);
    if (!season) return;
    choose(buttons, null);
    draw(season);
  });
  document.getElementById('cal-years').replaceChildren(make('div', 'ytabs', ...buttons), older);
  choose(buttons, buttons[0]);
  draw(recent[0]);
}

if (page) {
  whenSeen(page, async () => {
    const calendar = await load();
    drawComing(calendar.to_come);
    drawSeasons(calendar.seasons);
  });
}
