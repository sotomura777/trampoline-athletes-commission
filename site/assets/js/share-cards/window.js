// The share window: choose a card, choose what goes on it, share it or save it.
import { CARDS } from './cards.js';
import { MARKUP } from './markup.js';
import { EXPORT_SCALE, HEIGHT, WIDTH, loadFonts } from './kit.js';
import { printPhoto } from './person.js';
import {
  OWN_RESULT, closestRival, fileName, fullName, headlineStats, ownResult, partnersOf, rivalsOf, sharedMeasures,
  withPartnerGender,
} from './choices.js';

const DATA_FILE = '/data/share_cards.json';
const bestsFile = (gender) => `/data/share_card_bests/${gender}.json`;
const PHOTO_FILE = '/data/photos.json';
const momentsFile = (id) => `/data/share_cards/${id}.json`;
let dataPromise = null;
let dialog = null;
let data = null;
let blob = null;
let drawing = 0;
const state = { id: null, photo: null, frame: { zoom: 1, x: 0, y: 0 }, rivals: [], partners: [] };

const find = (selector) => dialog.querySelector(selector);
const field = (name) => find('form').elements[name];
const card = () => data.athletes[state.id];

async function readJson(address) {
  const answer = await fetch(address);
  if (!answer.ok) throw new Error(address);
  return answer.json();
}

function loadData() {
  dataPromise ||= readJson(DATA_FILE).catch((problem) => {
    dataPromise = null;
    throw problem;
  });
  return dataPromise;
}

// the numbers to compare with a rival: one file for women and one for men
async function loadBests(gender) {
  if (data.with_bests?.includes(gender)) return;
  const bests = await readJson(bestsFile(gender));
  Object.entries(bests).forEach(([wgId, own]) => { data.athletes[wgId].bests = own; });
  data.with_bests = [...(data.with_bests || []), gender];
}

function fillSelect(name, options) {
  field(name).replaceChildren(...options.map(([value, label]) => new Option(label, value)));
}

const typedResult = () => ownResult(
  { measure: field('measure').value, value: field('value').value, event: field('event').value },
  card(),
  data,
);

// the result on the card: one of ours, or the one the athlete typed
function currentMoment() {
  const kind = field('card').value;
  const list = kind === 'pair' ? 'pairs' : 'moments';
  const chosen = field(kind === 'pair' ? 'pair' : 'moment').value;
  if (chosen !== OWN_RESULT) {
    const moment = card()[list].find((one) => one.id === chosen);
    return kind === 'pair' && moment ? withPartnerGender(moment, card(), data) : moment;
  }
  const typed = typedResult();
  if (kind !== 'pair') return typed;
  const partner = state.partners.find((other) => other.label === field('partner').value)?.card;
  if (!typed || !partner) return null;
  const label = typed.label === 'New personal best' ? 'New result' : typed.label;
  return { ...typed, label, caption: 'synchronised trampoline', partner };
}

function currentRival() {
  return state.rivals.find((rival) => rival.label === field('rival').value);
}

function updateMeasures() {
  const rival = currentRival();
  const before = field('compare').value;
  const measures = rival ? sharedMeasures(card(), rival.card, data) : [];
  fillSelect('compare', measures.map((measure) => [measure.id, measure.name]));
  if (measures.some((measure) => measure.id === before)) field('compare').value = before;
}

function showFields() {
  const kind = field('card').value;
  const own = (['number', 'flight'].includes(kind) && field('moment').value === OWN_RESULT)
    || (kind === 'pair' && field('pair').value === OWN_RESULT);
  dialog.querySelectorAll('[data-for]').forEach((part) => {
    const uses = part.dataset.for.split(' ');
    const wanted = uses.includes(kind) || (own && (uses.includes('own') || uses.includes(`own${kind}`)));
    part.hidden = !wanted;
  });
  find('[data-typed]').hidden = field('measure').value === 'final';
  const withPhoto = Boolean(state.photo);
  find('.sk-zoom').hidden = !withPhoto;
  find('[data-do="remove"]').hidden = !withPhoto;
  find('.sk-file span').textContent = withPhoto ? 'Change photo' : 'Add your photo';
  find('.sk-view').classList.toggle('sk-drag', withPhoto && ['select', 'flight'].includes(kind));
}

// what is missing before this card can be drawn, or nothing
function missing(kind, moment, rival) {
  if (kind === 'pair' && !moment) return 'Pick your partner from the list and type your result.';
  if (['number', 'flight'].includes(kind) && !moment) return 'Type the value of your new result.';
  if (kind === 'duel' && !rival) return 'Pick an athlete from the list.';
  return '';
}

async function redraw() {
  const turn = ++drawing;
  const kind = field('card').value;
  const moment = currentMoment();
  const rival = currentRival();
  showFields();
  const problem = missing(kind, moment, rival);
  find('.sk-error').textContent = problem;
  setReady(false);
  if (problem) return;
  const sheet = document.createElement('canvas');
  sheet.width = WIDTH * EXPORT_SCALE;
  sheet.height = HEIGHT * EXPORT_SCALE;
  const ctx = sheet.getContext('2d');
  ctx.scale(EXPORT_SCALE, EXPORT_SCALE);
  const measures = rival ? sharedMeasures(card(), rival.card, data) : [];
  try {
    await loadFonts();
    await CARDS[kind].draw(ctx, {
      card: card(),
      moment,
      stats: headlineStats(card(), data.metrics),
      rival: rival?.card,
      duel: measures.find((measure) => measure.id === field('compare').value) || measures[0],
      photo: state.photo,
      photoFrame: state.frame,
      checked: moment?.kind !== 'own',
    });
  } catch {
    if (turn === drawing) find('.sk-error').textContent = 'This card could not be drawn. Please try another one.';
    return;
  }
  if (turn !== drawing) return;
  const canvas = find('canvas');
  canvas.getContext('2d').drawImage(sheet, 0, 0);
  canvas.setAttribute('aria-label', `${CARDS[kind].name}: ${fullName(card())}`);
  // the image is ready before the button is pressed: phones only open the share sheet right after a touch
  const image = await new Promise((resolve) => { sheet.toBlob(resolve, 'image/png'); });
  if (turn !== drawing) return;
  blob = image;
  setReady(Boolean(image));
}

function setReady(ready) {
  dialog.querySelectorAll('.sk-main').forEach((button) => { button.disabled = !ready; });
}

const imageFile = () => new File([blob], fileName(card(), field('card').value), { type: 'image/png' });

async function share() {
  try {
    await navigator.share({ files: [imageFile()] });
  } catch (problem) {
    if (problem.name !== 'AbortError') save();
  }
}

function save() {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = fileName(card(), field('card').value);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}

function resetFrame() {
  state.frame = { zoom: 1, x: 0, y: 0 };
  field('zoom').value = 1;
}

async function choosePhoto(file) {
  if (!file) return;
  try {
    state.photo = await printPhoto(file);
    resetFrame();
    await redraw();
  } catch {
    find('.sk-error').textContent = 'This photo could not be opened. Try a JPG or PNG.';
  }
}

function dragPhoto() {
  const canvas = find('canvas');
  let last = null;
  canvas.addEventListener('pointerdown', (event) => {
    if (!find('.sk-view').classList.contains('sk-drag')) return;
    last = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', (event) => {
    if (!last) return;
    const scale = WIDTH / canvas.clientWidth;
    state.frame.x += (event.clientX - last[0]) * scale;
    state.frame.y += (event.clientY - last[1]) * scale;
    last = [event.clientX, event.clientY];
    redraw();
  });
  const stop = () => { last = null; };
  canvas.addEventListener('pointerup', stop);
  canvas.addEventListener('pointercancel', stop);
}

function create() {
  dialog = document.createElement('dialog');
  dialog.className = 'sk-window';
  dialog.innerHTML = MARKUP;
  document.body.append(dialog);
  const canShare = navigator.canShare?.({ files: [new File([''], 'card.png', { type: 'image/png' })] });
  find('[data-do="share"]').hidden = !canShare;
  find('[data-do="save"]').classList.toggle('sk-second', Boolean(canShare));
  find('[data-do="share"]').addEventListener('click', share);
  find('[data-do="save"]').addEventListener('click', save);
  find('[data-do="remove"]').addEventListener('click', () => {
    state.photo = null;
    field('photo').value = '';
    redraw();
  });
  field('photo').addEventListener('change', (event) => choosePhoto(event.target.files[0]));
  find('form').addEventListener('input', (event) => {
    if (event.target.name === 'photo') return;
    if (event.target.name === 'zoom') state.frame.zoom = Number(event.target.value);
    if (event.target.name === 'rival') updateMeasures();
    redraw();
  });
  // Enter in a text box must not close the window
  find('form').addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && event.target.matches('input')) event.preventDefault();
  });
  dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
  dragPhoto();
}

function fillList(selector, people) {
  find(selector).replaceChildren(...people.map((person) => new Option('', person.label)));
}

function fillChoices(id) {
  const own = [OWN_RESULT, 'My new result, not on the site yet'];
  const { moments, pairs, highlight, season } = card();
  fillSelect('moment', [
    ...moments.map((moment) => [moment.id, `${moment.label}: ${moment.value}, ${momentDetail(moment)}`]),
    own,
  ]);
  if (highlight) field('moment').value = highlight.moment;
  fillSelect('pair', [...pairs.map((one) => [one.id, `${one.value} with ${fullName(one.partner)}, ${one.event}`]), own]);
  const shared = pairs.find((one) => one.id === highlight?.moment);
  if (shared) field('pair').value = shared.id;
  const metrics = Object.entries(data.metrics[card().discipline]).map(([metric, meta]) => [metric, meta.name]);
  fillSelect('measure', [['final', 'I am in the final'], ['place', 'Place'], ...metrics]);
  state.rivals = rivalsOf(id, data);
  state.partners = partnersOf(id, data);
  fillList('#sk-rivals', state.rivals);
  fillList('#sk-partners', state.partners);
  field('rival').value = closestRival(id, state.rivals, data)?.label || '';
  updateMeasures();
  const tab = (kind) => find(`input[value="${kind}"]`).closest('label');
  tab('duel').hidden = !state.rivals.length;
  tab('pair').hidden = !pairs.length && card().discipline !== 'TRA';
  tab('season').hidden = !season;
  find('input[value="number"]').checked = true;
}

export async function openWindow(id) {
  data = await loadData();
  const [own, photos] = await Promise.all([
    readJson(momentsFile(id)), readJson(PHOTO_FILE).catch(() => ({})), loadBests(data.athletes[id].gender),
  ]);
  Object.assign(data.athletes[id], own, { photos: photos[id] });
  if (!dialog) create();
  if (state.id !== id) {
    state.id = id;
    state.photo = null;
    resetFrame();
    find('form').reset();
    find('h2').textContent = fullName(card());
    fillChoices(id);
  }
  dialog.showModal();
  await redraw();
}

function momentDetail(moment) {
  return moment.metric ? `${data.metrics[moment.discipline][moment.metric].name.toLowerCase()}` : moment.event;
}
