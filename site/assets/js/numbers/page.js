// The charts of /stats and of the pages of each apparatus. Reads /data/sport_numbers.json.
import { flagIcon, make } from '../preview/parts.js';
import { once } from '../world/scope.js';
import { lineChart } from './line-chart.js';

const TEXTS = {
  athletes: ['How many athletes compete', 'Seniors in the first round'],
  countries: ['How many countries take part', 'Countries in the first round. Neutral athletes are not a country here'],
  difficulty: ['Difficulty', 'Average of the best 8 in qualification'],
  execution: ['Execution', 'Average of the best 8 in qualification, best routine'],
  time_of_flight: ['Time of flight', 'Average of the best 8 in qualification, best routine, in seconds'],
  synchronisation: ['Synchronisation', 'Average of the best 8 pairs in qualification, best routine'],
};
const COUNTS = ['athletes', 'countries'];
const PASSES = ['DMT', 'TUM'];
const TWO_COLUMNS = 900;
const GAP = 24;
const load = once('/data/sport_numbers.json');

function wordsOf(name, discipline) {
  const [title, about] = TEXTS[name];
  if (name === 'athletes' && discipline === 'SYN') return ['How many pairs compete', about];
  return [title, PASSES.includes(discipline) ? about.replace('best routine', 'best pass') : about];
}

// several competitions in one year: the best eight are the ones of the year
const ofTheYear = (words) => words.replace('in qualification', 'of the year')
  .replace('in the first round', 'in at least one competition of the year');

const key = () => make('div', 'sn-key', make('span', 'sn-key-men', 'Men'), make('span', 'sn-key-women', 'Women'));

function chartCard(chart, discipline, width, notes, wholeYear = false) {
  const [title, words] = wordsOf(chart.name, discipline);
  const about = wholeYear ? ofTheYear(words) : words;
  const held = COUNTS.includes(chart.name) ? chart.years.map((year) => notes[year]).filter(Boolean) : [];
  const breaks = chart.parts.length > 1 ? ['The line breaks where the marks changed scale: the two sides cannot be compared.'] : [];
  return make('div', `card sn-card sn-${discipline.toLowerCase()}`, make('h3', 't', title), make('div', 's', about), key(),
    lineChart(chart, width, COUNTS.includes(chart.name)), make('div', 'n', [...held, ...breaks].join(' ')));
}

function countryRow({ country, places }, most) {
  const bar = make('i', 'sn-bar');
  bar.style.width = `${(100 * places) / most}%`;
  return make('li', '', make('span', 'sn-country', flagIcon(country), country), make('span', 'sn-bar-room', bar),
    make('b', '', String(places)));
}

function topCard(top, discipline, wholeYear) {
  const most = Math.max(...['Women', 'Men'].flatMap((gender) => top[gender].map((one) => one.places)));
  const lists = ['Women', 'Men'].map((gender) => make('div', '', make('h4', '', gender),
    make('ol', '', ...top[gender].map((one) => countryRow(one, most)))));
  return make('div', `card sn-card sn-${discipline.toLowerCase()}`, make('h3', 't', 'Who reaches the top 8'),
    make('div', 's', `Places in the top 8 of ${wholeYear ? 'the year' : 'qualification'}, ${top.from} to ${top.to}`),
    make('div', 'sn-top', ...lists));
}

// the drawing fills the card: half of the room on a computer, all of it on a phone
function widthInside(room) {
  const isWide = room >= TWO_COLUMNS;
  return Math.floor(isWide ? (room - GAP) / 2 - 44 : room - 28);
}

// draws when the place gets a width: when its page opens and when the window changes. A hidden page has none and downloads nothing.
function whenItHasWidth(place, draw) {
  let last = 0;
  new ResizeObserver(() => {
    if (!place.clientWidth || place.clientWidth === last) return;
    last = place.clientWidth;
    draw();
  }).observe(place);
}

// the buttons of one group: calls change(value) with the one that is pressed
function group(page, name, change) {
  const buttons = [...page.querySelectorAll(`[data-${name}]`)];
  const mark = (chosen) => buttons.forEach((button) => {
    button.classList.toggle('on', button === chosen);
    button.setAttribute('aria-pressed', String(button === chosen));
  });
  buttons.forEach((button) => button.addEventListener('click', () => {
    mark(button);
    change(button.dataset[name]);
  }));
  mark(buttons[0]);
}

function statisticsPage(page) {
  const evolution = document.getElementById('t-ev');
  const scores = document.getElementById('t-sc');
  const room = evolution.parentElement;
  const chosen = { scope: 'worlds', discipline: 'TRA' };
  const draw = async () => {
    const data = await load();
    if (!room.clientWidth) return;
    const { discipline } = chosen;
    const { notes, disciplines, whole_year: wholeYear } = data[chosen.scope];
    const numbers = disciplines[discipline];
    if (!numbers) {
      [evolution, scores].forEach((view) => view.replaceChildren(make('p', 'sn-none', 'This discipline is not in these competitions.')));
      return;
    }
    const cards = (charts) => charts.map((chart) => chartCard(chart, discipline, widthInside(room.clientWidth), notes, wholeYear));
    evolution.replaceChildren(...cards(numbers.evolution));
    scores.replaceChildren(...cards(numbers.scores), topCard(numbers.top, discipline, wholeYear));
  };
  Object.keys(chosen).forEach((name) => group(page, name, (value) => {
    chosen[name] = value;
    draw();
  }));
  whenItHasWidth(room, draw);
}

// two charts of the World Championships on the page of an apparatus, chosen by the page: data-numbers="TRA difficulty time_of_flight"
function apparatusCharts(place) {
  const [discipline, ...names] = place.dataset.numbers.split(' ');
  whenItHasWidth(place, async () => {
    const { notes, disciplines } = (await load()).worlds;
    if (!place.clientWidth) return;
    const charts = [...disciplines[discipline].evolution, ...disciplines[discipline].scores];
    const width = widthInside(place.clientWidth);
    place.replaceChildren(...names.map((name) => chartCard(charts.find((one) => one.name === name), discipline, width, notes)));
  });
}

const statistics = document.getElementById('v-stats');
if (statistics) statisticsPage(statistics);
document.querySelectorAll('[data-numbers]').forEach(apparatusCharts);
