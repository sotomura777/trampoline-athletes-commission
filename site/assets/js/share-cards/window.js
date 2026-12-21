// The share window: choose a card, choose what goes on it, share it or save it.
import { CARDS } from './cards.js';
import { EXPORT_SCALE, HEIGHT, WIDTH, loadFonts } from './kit.js';
import { printPhoto } from './person.js';
import {
  OWN_RESULT, closestRival, fileName, fullName, headlineStats, ownResult, rivalsOf, sharedMeasures,
} from './choices.js';

const DATA_FILE = '/data/share_cards.json';
const PHOTO_FILE = '/data/photos.json';
const momentsFile = (id) => `/data/share_cards/${id}.json`;
const tabs = Object.entries(CARDS)
  .map(([id, kind]) => `<label><input type="radio" name="card" value="${id}"><span>${kind.name}</span></label>`)
  .join('');

const MARKUP = `
  <form class="sk-form" method="dialog">
    <div class="sk-view"><canvas width="${WIDTH * EXPORT_SCALE}" height="${HEIGHT * EXPORT_SCALE}" role="img"></canvas></div>
    <div class="sk-side">
      <button class="sk-close" type="submit" aria-label="Close">×</button>
      <h2></h2>
      <fieldset class="sk-tabs" aria-label="Card">${tabs}</fieldset>
      <label class="sk-field" data-for="number flight"><span>What to show</span><select name="moment"></select></label>
      <div class="sk-own" data-for="own">
        <label class="sk-field"><span>Measure</span><select name="measure"></select></label>
        <label class="sk-field"><span>Value</span><input name="value" inputmode="decimal" maxlength="6" autocomplete="off"></label>
        <label class="sk-field sk-wide"><span>Competition</span>
          <input name="event" maxlength="40" autocomplete="off" placeholder="World Cup 2027, Baku"></label>
        <p class="sk-note sk-wide">The card says "Entered by the athlete" until the result is in our database.</p>
      </div>
      <label class="sk-field" data-for="duel"><span>Against</span>
        <input name="rival" list="sk-rivals" autocomplete="off"><datalist id="sk-rivals"></datalist></label>
      <label class="sk-field" data-for="duel"><span>Compare</span><select name="compare"></select></label>
      <div class="sk-photo" data-for="select flight">
        <label class="sk-file"><input type="file" name="photo" accept="image/*"><span>Add your photo</span></label>
        <button class="sk-plain" type="button" data-do="remove">Remove photo</button>
        <label class="sk-field sk-zoom"><span>Zoom</span>
          <input type="range" name="zoom" min="1" max="3" step="0.02" value="1"></label>
        <p class="sk-note">Your photo stays on your device. Drag the card to move it.</p>
      </div>
      <p class="sk-error" role="alert"></p>
      <div class="sk-actions">
        <button class="sk-main" type="button" data-do="share">Share</button>
        <button class="sk-main sk-second" type="button" data-do="save">Save image</button>
      </div>
      <p class="sk-note">Scores come from the official results we hold. Difficulty, execution and time of flight come only from
        qualifications of the World Championships and European Championships. Bests belong to one era of the rules.
        Something missing? Use "Fix or add data".</p>
    </div>
  </form>`;

let dataPromise = null;
let dialog = null;
let data = null;
let blob = null;
let drawing = 0;
const state = { id: null, photo: null, frame: { zoom: 1, x: 0, y: 0 }, rivals: [] };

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

function fillSelect(name, options) {
  field(name).replaceChildren(...options.map(([value, label]) => new Option(label, value)));
}

function currentMoment() {
  if (field('moment').value !== OWN_RESULT) return card().moments.find((moment) => moment.id === field('moment').value);
  const typed = { measure: field('measure').value, value: field('value').value, event: field('event').value };
  return ownResult(typed, card(), data);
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
  const own = ['number', 'flight'].includes(kind) && field('moment').value === OWN_RESULT;
  dialog.querySelectorAll('[data-for]').forEach((part) => {
    const uses = part.dataset.for.split(' ');
    part.hidden = !(uses.includes(kind) || (own && uses.includes('own')));
  });
  const withPhoto = Boolean(state.photo);
  find('.sk-zoom').hidden = !withPhoto;
  find('[data-do="remove"]').hidden = !withPhoto;
  find('.sk-file span').textContent = withPhoto ? 'Change photo' : 'Add your photo';
  find('.sk-view').classList.toggle('sk-drag', withPhoto && ['select', 'flight'].includes(kind));
}

// what is missing before this card can be drawn, or nothing
function missing(kind, moment, rival) {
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

export async function openWindow(id) {
  data = await loadData();
  const [own, photos] = await Promise.all([readJson(momentsFile(id)), readJson(PHOTO_FILE).catch(() => ({}))]);
  Object.assign(data.athletes[id], own, { photos: photos[id] });
  if (!dialog) create();
  if (state.id !== id) {
    state.id = id;
    state.photo = null;
    resetFrame();
    find('form').reset();
    find('h2').textContent = fullName(card());
    fillSelect('moment', [
      ...card().moments.map((moment) => [moment.id, `${moment.label}: ${moment.value}, ${momentDetail(moment)}`]),
      [OWN_RESULT, 'My new result, not on the site yet'],
    ]);
    const metrics = Object.entries(data.metrics[card().discipline]);
    fillSelect('measure', [...metrics.map(([metric, meta]) => [metric, meta.name]), ['place', 'Place']]);
    state.rivals = rivalsOf(id, data);
    find('datalist').replaceChildren(...state.rivals.map((rival) => new Option('', rival.label)));
    field('rival').value = closestRival(id, state.rivals, data)?.label || '';
    updateMeasures();
    find('input[value="duel"]').closest('label').hidden = !state.rivals.length;
    find('input[value="number"]').checked = true;
  }
  dialog.showModal();
  await redraw();
}

function momentDetail(moment) {
  return moment.metric ? `${data.metrics[moment.discipline][moment.metric].name.toLowerCase()}` : moment.event;
}
