// The posts of a competition in the shape of the Instagram feed: 360 x 450 units, 1080 x 1350 pixels.
// view = { card, moment, photo, photoFrame }, like the cards of cards.js, which are the shape of a story.
import { COLOURS, WIDTH, bigText, brand, flag, flagPicture, footer, nameText, picture, smallText } from './kit.js';
import { drawBackground, drawShaft, drawStage, drawStrip } from './equipment.js';
import { coverPhoto, creditOf, flyingFigure, siteFlight } from './person.js';

export const POST_HEIGHT = 450;
const BASE = 104;   // the blue band with the name
const SITE_PHOTO_SCALE = 0.62;

function framedPhoto(ctx, view) {
  ctx.save();
  ctx.translate(248, 178);
  ctx.rotate(0.06);
  ctx.fillStyle = 'rgba(15, 35, 160, .22)';
  ctx.fillRect(-112, -128, 212, 290);
  ctx.fillStyle = '#fff';
  ctx.fillRect(-102, -142, 212, 290);
  const box = { x: -94, y: -134, width: 196, height: 274 };
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.width, box.height);
  ctx.clip();
  coverPhoto(ctx, view.photo, box, view.photoFrame);
  ctx.restore();
}

async function athleteInFlight(ctx, { card, moment }) {
  if (!card.photos?.flight) {
    const [size, y] = moment.discipline === 'TUM' ? [265, 184] : [330, 178];
    await flyingFigure(ctx, card, moment.discipline, 250, y, size);
    return;
  }
  ctx.save();
  ctx.translate(104, 0);
  ctx.scale(SITE_PHOTO_SCALE, SITE_PHOTO_SCALE);
  await siteFlight(ctx, card.photos.flight);
  ctx.restore();
}

// '63.32' goes on two lines, so it can be larger
const valueLines = (value) => (value.includes('.') ? [value.split('.')[0], `.${value.split('.')[1]}`] : [value]);

async function flightPost(ctx, view) {
  const { card, moment } = view;
  await drawBackground(ctx, 'flight', moment.discipline);
  if (view.photo) framedPhoto(ctx, view);
  ctx.fillStyle = '#1f3fd8';
  ctx.fillRect(0, POST_HEIGHT - BASE, WIDTH, BASE);
  ctx.fillStyle = '#3a5cf0';
  ctx.fillRect(0, POST_HEIGHT - BASE, WIDTH, 4);
  if (!view.photo) await athleteInFlight(ctx, view);
  const lines = valueLines(moment.value);
  lines.forEach((line, index) => {
    bigText(ctx, line, 14, 86 + index * 74, { size: 94, width: 116, colour: COLOURS.navy });
  });
  const below = 86 + (lines.length - 1) * 74 + 25;
  const next = smallText(ctx, moment.label, 20, below, { size: 15, width: 104, weight: 700, colour: COLOURS.red });
  smallText(ctx, moment.caption, 20, next, { size: 13, width: 102, weight: 700, colour: COLOURS.navy });
  const symbol = await picture('/assets/logo/symbol.svg');
  if (symbol) ctx.drawImage(symbol, 20, 290, 38, 38);
  nameText(ctx, card, 22, 414, { size: 46, first: 26, width: 192 });
  flag(ctx, await flagPicture(card.country), WIDTH - 47, 358);
  smallText(ctx, moment.event, WIDTH - 20, 393, { size: 11, width: 118, align: 'right' });
  footer(ctx, !view.photo && card.photos?.flight ? creditOf(card.photos.flight) : '', POST_HEIGHT);
}

async function numberPost(ctx, view) {
  const { card, moment } = view;
  await drawBackground(ctx, 'number', moment.discipline, [62, moment.discipline === 'TUM' ? 270 : 262]);
  await brand(ctx, 26, 20);
  const colour = moment.discipline === 'TUM' ? '#fff' : COLOURS.pink;
  bigText(ctx, moment.label, 46, 108, { size: 38, width: 290, colour });
  bigText(ctx, moment.value, 42, 222, { size: 138, width: 300 });
  smallText(ctx, moment.caption, 48, 243, { size: 13, width: 290 });
  nameText(ctx, card, 26, 327, { size: 46, first: 26, width: 308 });
  const shift = flag(ctx, await flagPicture(card.country), 26, 334, 22);
  smallText(ctx, moment.event, 26 + shift, 345, { size: 11, width: 296 });
  await drawStrip(ctx, moment.discipline, POST_HEIGHT);
  footer(ctx, '', POST_HEIGHT);
}

async function pairPost(ctx, view) {
  const { card, moment } = view;
  drawStage(ctx, 200, 120);
  drawShaft(ctx);
  await flyingFigure(ctx, card, 'TRA', 160, 104, 176);
  await flyingFigure(ctx, moment.partner, 'TRA', 282, 104, 176);
  await brand(ctx, 22, 20);
  bigText(ctx, moment.label, 24, 200, { size: 26, width: 312, colour: COLOURS.pink });
  bigText(ctx, moment.value, 20, 262, { size: 78, width: 130 });
  const below = smallText(ctx, moment.caption, 160, 222, { size: 13, width: 180 });
  smallText(ctx, moment.event, 160, below + 2, { size: 12, width: 180 });
  await pairName(ctx, card, 304, '#fff');
  await pairName(ctx, moment.partner, 344, COLOURS.pink);
  await drawStrip(ctx, 'TRA', POST_HEIGHT);
  footer(ctx, '', POST_HEIGHT);
}

async function pairName(ctx, person, y, colour) {
  bigText(ctx, person.last, 23, y, { size: 44, width: 200, colour });
  flag(ctx, await flagPicture(person.country), WIDTH - 51, y - 21);
  smallText(ctx, person.first, WIDTH - 60, y - 7, { size: 12, width: 80, align: 'right' });
}

export const POSTS = { flight: flightPost, number: numberPost, pair: pairPost };
