// The words, the numbers and the order of the marks, for the personal bests and the national records.
import { make } from '../preview/parts.js';

export const DISCIPLINES = { TRA: 'Trampoline', DMT: 'Double mini', TUM: 'Tumbling' };
export const MARKS = {
  total: 'Score',
  execution: 'Execution',
  difficulty: 'Difficulty',
  time_of_flight: 'Time of flight',
  horizontal_displacement: 'HD',
};
const ONE_DECIMAL = ['difficulty'];

export const inNumbers = (mark, value) => value.toFixed(ONE_DECIMAL.includes(mark) ? 1 : 2);
export const stillInUse = (period) => period.endsWith('-');
export const inWords = (period) => (stillInUse(period) ? `since ${period.slice(0, -1)}` : period.replace('-', '–'));
export const newestFirst = (a, b) => b.period.localeCompare(a.period);

export function rules(discipline, bests) {
  const kind = discipline === 'TRA' ? 'Voluntary · ' : '';
  const titled = (text) => (kind ? kind + text : text[0].toUpperCase() + text.slice(1));
  const own = bests.filter((best) => best.discipline === discipline);
  const free = own.filter((best) => !best.compulsory);
  const compulsory = [...new Set(own.filter((best) => best.compulsory).sort(newestFirst).map((best) => best.compulsory))];
  return [
    { title: titled('rules in use'), bests: free.filter((best) => stillInUse(best.period)) },
    { title: titled('earlier rules'), bests: free.filter((best) => !stillInUse(best.period)) },
    ...compulsory.map((name) => ({
      title: `Compulsory · ${name}`, compulsory: true, bests: own.filter((best) => best.compulsory === name),
    })),
  ].filter((group) => group.bests.length);
}

// a mark made in a competition that is not one of the major ones, or that no official sheet confirms, always says so
export function placeOf(best) {
  const words = [best.event, best.year, best.phase].filter(Boolean).join(' · ');
  const notes = [best.small && 'smaller competition', best.one_source && 'one source only'].filter(Boolean);
  return [words, ...notes.flatMap((note) => [' ', make('span', 'pb-small', note)])];
}

const files = {};
export function read(folder, name) {
  const address = `/data/${folder}/${name}.json`;
  files[address] ||= fetch(address).then((answer) => (answer.ok ? answer.json() : null));
  return files[address];
}
