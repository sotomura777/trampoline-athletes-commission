// The four share cards. Each one draws itself on a canvas of 360 x 640 units.
// view = { card, moment, stats, rival, duel, photo, photoFrame, checked }
import { COLOURS, HEIGHT, WIDTH, bigText, brand, flag, flagPicture, nameText, picture, smallText } from './kit.js';
import { drawBackground, drawShaft, drawStage, drawStrip } from './equipment.js';
import { coverPhoto, flyingFigure, photoOnStage, sitePhoto, standingFigure } from './person.js';

const DISCIPLINES = { TRA: 'trampoline', DMT: 'double mini', TUM: 'tumbling' };
const UNCHECKED = 'Entered by the athlete';

const rulesOf = (moment) => (moment.era ? `, ${moment.era} rules` : '');

async function selectScreen(ctx, view) {
  const { card } = view;
  drawStage(ctx, 216, 280);
  drawShaft(ctx);
  if (view.photo) {
    photoOnStage(ctx, view.photo, { x: 0, y: 40, width: WIDTH, height: 400 }, view.photoFrame);
  } else if (card.photos?.stand) {
    const photo = await sitePhoto(card.photos.stand);
    ctx.drawImage(photo, 4, 62, 370, 370 * (photo.height / photo.width));
  } else {
    await standingFigure(ctx, card, 226, 300, 440);
  }
  const shade = ctx.createLinearGradient(0, 250, 0, 440);
  shade.addColorStop(0, 'rgba(8, 20, 105, 0)');
  shade.addColorStop(1, 'rgba(8, 20, 105, .97)');
  ctx.fillStyle = shade;
  ctx.fillRect(0, 250, WIDTH, HEIGHT - 250);
  await brand(ctx, 22, 24);
  const shift = flag(ctx, await flagPicture(card.country), 22, 322);
  smallText(ctx, `${card.country_name}, ${DISCIPLINES[card.discipline]}`, 22 + shift, 336);
  nameText(ctx, card, 21, 460, { size: 84, first: 52, width: 318, colour: COLOURS.pink });
  view.stats.forEach((stat, index) => {
    const x = 22 + index * 158;
    bigText(ctx, stat.value, x, 503, { size: 36, width: 146 });
    smallText(ctx, stat.caption, x, 520, { size: 12, width: 146 });
  });
  await drawStrip(ctx, card.discipline);
}

// '18.01' is split after the units, so it can be as large as the card allows
const numberLines = (value) => (value.includes('.') ? [value.split('.')[0], `.${value.split('.')[1]}`] : [value]);

async function inFlight(ctx, view) {
  const { card, moment } = view;
  await drawBackground(ctx, 'flight', moment.discipline);
  if (view.photo) {
    ctx.save();
    ctx.translate(246, 262);
    ctx.rotate(0.07);
    ctx.fillStyle = 'rgba(15, 35, 160, .22)';
    ctx.fillRect(-112, -162, 212, 360);
    ctx.fillStyle = '#fff';
    ctx.fillRect(-100, -178, 212, 360);
    const box = { x: -92, y: -170, width: 196, height: 344 };
    ctx.beginPath();
    ctx.rect(box.x, box.y, box.width, box.height);
    ctx.clip();
    coverPhoto(ctx, view.photo, box, view.photoFrame);
    ctx.restore();
  }
  ctx.fillStyle = '#1f3fd8';
  ctx.fillRect(0, HEIGHT - 118, WIDTH, 118);
  ctx.fillStyle = '#3a5cf0';
  ctx.fillRect(0, HEIGHT - 118, WIDTH, 5);
  if (!view.photo && card.photos?.flight) await flightPhoto(ctx, card.photos.flight);
  else if (!view.photo) await flyingFigure(ctx, card, moment.discipline, 248, 270, moment.discipline === 'TUM' ? 390 : 430);

  const lines = numberLines(moment.value);
  lines.forEach((line, index) => {
    bigText(ctx, line, 12, 112 + index * 88, { size: 112, width: 128, colour: COLOURS.navy });
  });
  const below = 112 + (lines.length - 1) * 88 + 30;
  const next = smallText(ctx, moment.label, 20, below, { size: 15, width: 106, weight: 700, colour: COLOURS.red });
  smallText(ctx, moment.caption, 20, next, { size: 14, width: 104, weight: 700, colour: COLOURS.navy });

  await brandOnly(ctx, 20, 462);
  nameText(ctx, card, 22, 608, { size: 54, first: 32, width: 208 });
  flag(ctx, await flagPicture(card.country), WIDTH - 47, 540);
  smallText(ctx, moment.event, WIDTH - 20, 576, { size: 12, width: 104, align: 'right' });
  if (!view.checked) smallText(ctx, UNCHECKED, 22, 628, { size: 10 });
}

async function flightPhoto(ctx, file) {
  const photo = await sitePhoto(file);
  const height = 566;
  const width = height * (photo.width / photo.height);
  ctx.save();
  ctx.translate(150 + width / 2, 14 + height / 2);
  ctx.rotate(Math.PI / 20);
  ctx.shadowColor = 'rgba(15, 35, 160, .2)';
  ctx.shadowOffsetX = -48;
  ctx.shadowOffsetY = 60;
  ctx.drawImage(photo, -width / 2, -height / 2, width, height);
  ctx.restore();
}

async function brandOnly(ctx, x, y) {
  const symbol = await picture('/assets/logo/symbol.svg');
  if (symbol) ctx.drawImage(symbol, x, y, 46, 46);
}

async function theNumber(ctx, view) {
  const { card, moment } = view;
  await drawBackground(ctx, 'number', moment.discipline);
  await brand(ctx, 26, 34);
  const onTrack = moment.discipline === 'TUM';
  const words = moment.label.split(' ');
  const split = [words.slice(0, Math.ceil(words.length / 2)).join(' '), words.slice(Math.ceil(words.length / 2)).join(' ')];
  split.filter(Boolean).forEach((line, index) => {
    bigText(ctx, line, 48, 160 + index * 35, { size: 42, width: 280, colour: onTrack ? '#fff' : COLOURS.pink });
  });
  bigText(ctx, moment.value, 42, 362, { size: 200, width: 306 });
  smallText(ctx, moment.caption, 50, 388, { size: 14, width: 284 });
  nameText(ctx, card, 26, 503, { size: 50, first: 29, width: 308 });
  const shift = flag(ctx, await flagPicture(card.country), 26, 514, 24);
  const line = view.checked ? `${moment.event}${rulesOf(moment)}` : [moment.event, UNCHECKED].filter(Boolean).join('. ');
  smallText(ctx, line, 26 + shift, 526, { size: 10.5, width: 296 });
  await drawStrip(ctx, moment.discipline);
}

async function duel(ctx, view) {
  const { card, rival } = view;
  drawStage(ctx, 180, 307);
  ctx.fillStyle = 'rgba(4, 12, 70, .55)';
  ctx.beginPath();
  ctx.moveTo(0, 352);
  ctx.lineTo(WIDTH, 262);
  ctx.lineTo(WIDTH, HEIGHT);
  ctx.lineTo(0, HEIGHT);
  ctx.fill();
  await brand(ctx, 24, 24);
  await drawSide(ctx, card, view.duel.values[0], 76, '#fff');
  if (rival) await drawSide(ctx, rival, view.duel.values[1], 330, COLOURS.pink);
  smallText(ctx, view.duel.caption, WIDTH - 24, 91, { width: 184, align: 'right' });
  versus(ctx, 283, 296);
  await drawStrip(ctx, card.discipline);
}

async function drawSide(ctx, card, value, top, colour) {
  const shift = flag(ctx, await flagPicture(card.country), 24, top);
  smallText(ctx, card.country_name, 24 + shift, top + 14, { width: 150 });
  nameText(ctx, card, 23, top + 121, { size: 82, first: 32, width: 314, colour });
  bigText(ctx, value, 24, top + 172, { size: 56, width: 190 });
}

function versus(ctx, x, y) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(Math.PI / 4);
  ctx.fillStyle = 'rgba(255, 255, 255, .14)';
  ctx.fillRect(-52, -52, 104, 104);
  ctx.fillStyle = COLOURS.red;
  ctx.fillRect(-43, -43, 86, 86);
  ctx.strokeStyle = '#fff';
  ctx.lineWidth = 3;
  ctx.strokeRect(-41.5, -41.5, 83, 83);
  ctx.restore();
  bigText(ctx, 'VS', x - 2, y + 15, { size: 42, align: 'center' });
}

export const CARDS = {
  number: { name: 'The number', draw: theNumber },
  select: { name: 'Select screen', draw: selectScreen },
  flight: { name: 'In flight', draw: inFlight },
  duel: { name: 'Duel', draw: duel },
};
