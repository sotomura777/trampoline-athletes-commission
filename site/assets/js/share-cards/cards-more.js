// Two more share cards: the synchronised pair and the season in numbers.
import { COLOURS, WIDTH, bigText, brand, flag, flagPicture, footer, nameText, smallText } from './kit.js';
import { drawBackground, drawShaft, drawStage, drawStrip } from './equipment.js';
import { flyingFigure } from './person.js';

const UNCHECKED = 'Entered by the athlete';

export async function pair(ctx, view) {
  const { card, moment } = view;
  drawStage(ctx, 190, 200);
  drawShaft(ctx);
  // the same shape at the same height: that is what synchronised is about
  await flyingFigure(ctx, card, 'TRA', 126, 190, 250);
  await flyingFigure(ctx, moment.partner, 'TRA', 274, 190, 250);
  await brand(ctx, 22, 24);
  bigText(ctx, moment.label, 24, 340, { size: 30, width: 312, colour: COLOURS.pink });
  bigText(ctx, moment.value, 20, 425, { size: 104, width: 160 });
  const below = smallText(ctx, moment.caption, 190, 372, { size: 14, width: 150 });
  smallText(ctx, moment.event, 190, below + 3, { size: 12, width: 150 });
  await pairName(ctx, card, 480, '#fff');
  await pairName(ctx, moment.partner, 530, COLOURS.pink);
  await drawStrip(ctx, 'TRA');
  footer(ctx, view.checked ? '' : UNCHECKED);
}

async function pairName(ctx, person, y, colour) {
  bigText(ctx, person.last, 23, y, { size: 54, width: 230, colour });
  flag(ctx, await flagPicture(person.country), WIDTH - 51, y - 38);
  smallText(ctx, person.first, WIDTH - 24, y - 4, { size: 12, width: 90, align: 'right' });
}

const count = (number, one, many) => (number === 1 ? one : many);

export async function season(ctx, view) {
  const { card } = view;
  const { season: numbers, discipline } = card;
  await drawBackground(ctx, 'number', discipline);
  await brand(ctx, 26, 34);
  const accent = discipline === 'TUM' ? '#fff' : COLOURS.pink;
  bigText(ctx, `My ${numbers.year} season`, 48, 148, { size: 42, width: 288, colour: accent });
  const top = [
    [numbers.competitions, count(numbers.competitions, 'competition', 'competitions')],
    [numbers.finals, count(numbers.finals, 'final', 'finals')],
    [numbers.medals, count(numbers.medals, 'medal', 'medals')],
  ].filter(([value], index) => index === 0 || value > 0);
  top.forEach(([value, words], index) => figure(ctx, String(value), words, 48 + index * 102, 250, 104, 92));
  const bottom = [
    [numbers.best_score, 'best score'],
    [numbers.best_result?.value, numbers.best_result?.event.replace(/ \d{4}/, '')],
  ].filter(([value]) => value);
  bottom.forEach(([value, words], index) => figure(ctx, value, words, 48 + index * 144, 350, 62, 134));
  nameText(ctx, card, 26, 503, { size: 50, first: 29, width: 308 });
  const shift = flag(ctx, await flagPicture(card.country), 26, 514, 24);
  smallText(ctx, coverage(numbers, discipline), 26 + shift, 526, { size: 10.5, width: 296 });
  await drawStrip(ctx, discipline);
  footer(ctx);
}

function figure(ctx, value, words, x, y, size, width) {
  bigText(ctx, value, x, y, { size, width });
  smallText(ctx, words, x + 2, y + 18, { size: 12.5, width });
}

function coverage(numbers, discipline) {
  const others = numbers.other_medals;
  if (!others) return 'Individual event, senior competitions';
  const where = discipline === 'TRA' ? 'synchro and teams' : 'teams';
  return `Individual event. Also ${others} ${count(others, 'medal', 'medals')} in ${where}`;
}
