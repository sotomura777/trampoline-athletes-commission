// The window with the post of one result: the image for the feed or for a story, and the words to paste under it.
import { CARDS } from './cards.js';
import { POSTS, POST_HEIGHT } from './post-cards.js';
import { entryOf, looksOf, measuresOf, momentOf } from './post-choices.js';
import { fileName, fullName } from './choices.js';
import { EXPORT_SCALE, HEIGHT, WIDTH, loadFonts } from './kit.js';
import { canShareImages, dragPhoto, saveImage, shareImage } from './hand-over.js';
import { printPhoto } from './person.js';

const SHAPES = { post: { name: 'Post', height: POST_HEIGHT, cards: POSTS }, story: { name: 'Story', height: HEIGHT, cards: null } };
const PHOTO_FILE = '/data/photos.json';
const LOOKS = { flight: 'In flight', number: 'The number' };
let dialog = null;
let image = null;
let drawing = 0;
const state = { card: null, entry: null, photo: null, frame: { zoom: 1, x: 0, y: 0 } };

const find = (selector) => dialog.querySelector(selector);
const field = (name) => find('form').elements[name];

const choice = (name, options) => options
  .map(({ id, name: label }) => `<label><input type="radio" name="${name}" value="${id}"><span>${label}</span></label>`)
  .join('');

const MARKUP = `
  <form class="sk-form" method="dialog">
    <div class="sk-view sk-post"><canvas role="img"></canvas></div>
    <div class="sk-side">
      <button class="sk-close" type="submit" aria-label="Close">×</button>
      <h2></h2>
      <fieldset class="sk-tabs sk-two" aria-label="Shape">
        ${choice('shape', Object.entries(SHAPES).map(([id, { name }]) => ({ id, name })))}</fieldset>
      <fieldset class="sk-tabs sk-two" aria-label="Look" data-part="look">
        ${choice('look', Object.entries(LOOKS).map(([id, name]) => ({ id, name })))}</fieldset>
      <fieldset class="sk-tabs sk-two" aria-label="What to show" data-part="measure"></fieldset>
      <div class="sk-photo" data-part="photo">
        <label class="sk-file"><input type="file" name="photo" accept="image/*"><span></span></label>
        <button class="sk-plain" type="button" data-do="remove">Remove photo</button>
        <label class="sk-field sk-zoom"><span>Zoom</span>
          <input type="range" name="zoom" min="1" max="3" step="0.02" value="1"></label>
        <p class="sk-note">Your photo stays on your device. Drag the image to move it.</p>
      </div>
      <label class="sk-field"><span>Caption</span><textarea name="text" rows="6"></textarea></label>
      <button class="sk-plain sk-copy" type="button" data-do="copy">Copy the caption</button>
      <p class="sk-error" role="alert"></p>
      <div class="sk-actions">
        <button class="sk-main" type="button" data-do="share">Share</button>
        <button class="sk-main sk-second" type="button" data-do="save">Save image</button>
      </div>
    </div>
  </form>`;

const lookNow = () => (looksOf(state.entry).includes('pair') ? 'pair' : field('look').value);

function showParts() {
  const look = lookNow();
  const withPhoto = Boolean(state.photo);
  find('[data-part="look"]').hidden = look === 'pair';
  find('[data-part="measure"]').hidden = measuresOf(state.entry).length < 2;
  find('[data-part="photo"]').hidden = look !== 'flight';
  find('.sk-zoom').hidden = !withPhoto;
  find('[data-do="remove"]').hidden = !withPhoto;
  find('.sk-file span').textContent = withPhoto ? 'Change photo' : 'Add your photo';
  find('.sk-view').classList.toggle('sk-drag', withPhoto && look === 'flight');
}

function setReady(ready) {
  dialog.querySelectorAll('.sk-main').forEach((button) => { button.disabled = !ready; });
}

async function redraw() {
  const turn = ++drawing;
  const { height, cards } = SHAPES[field('shape').value];
  const look = lookNow();
  showParts();
  setReady(false);
  find('.sk-error').textContent = '';
  const sheet = document.createElement('canvas');
  sheet.width = WIDTH * EXPORT_SCALE;
  sheet.height = height * EXPORT_SCALE;
  const ctx = sheet.getContext('2d');
  ctx.scale(EXPORT_SCALE, EXPORT_SCALE);
  const moment = momentOf(state.entry, field('measure')?.value || measuresOf(state.entry)[0].id);
  const view = { card: state.card, moment, photo: state.photo, photoFrame: state.frame, checked: true };
  try {
    await loadFonts();
    await (cards ? cards[look] : CARDS[look].draw)(ctx, view);
  } catch {
    if (turn === drawing) find('.sk-error').textContent = 'This image could not be drawn. Please try again.';
    return;
  }
  const blob = await new Promise((resolve) => { sheet.toBlob(resolve, 'image/png'); });
  if (turn !== drawing) return;
  const canvas = find('canvas');
  canvas.width = sheet.width;
  canvas.height = sheet.height;
  canvas.getContext('2d').drawImage(sheet, 0, 0);
  canvas.setAttribute('aria-label', `${fullName(state.card)}: ${moment.label}, ${moment.value}, ${moment.caption}, ${moment.event}`);
  // ready before the button is pressed: phones only open the share sheet right after a touch
  image = new File([blob], fileName(state.card, `${moment.event} ${field('shape').value}`), { type: 'image/png' });
  setReady(true);
}

function resetPhoto() {
  state.photo = null;
  state.frame = { zoom: 1, x: 0, y: 0 };
  field('zoom').value = 1;
  field('photo').value = '';
}

async function choosePhoto(file) {
  if (!file) return;
  try {
    const photo = await printPhoto(file);
    resetPhoto();
    state.photo = photo;
    await redraw();
  } catch {
    find('.sk-error').textContent = 'This photo could not be opened. Try a JPG or PNG.';
  }
}

async function copyText(button) {
  try {
    await navigator.clipboard.writeText(field('text').value);
    button.textContent = 'Copied';
  } catch {
    field('text').select();
    button.textContent = 'Selected: now copy it';
  }
  setTimeout(() => { button.textContent = 'Copy the caption'; }, 2500);
}

function create() {
  dialog = document.createElement('dialog');
  dialog.className = 'sk-window';
  dialog.innerHTML = MARKUP;
  document.body.append(dialog);
  const canShare = canShareImages();
  find('[data-do="share"]').hidden = !canShare;
  find('[data-do="save"]').classList.toggle('sk-second', canShare);
  find('[data-do="share"]').addEventListener('click', () => shareImage(image));
  find('[data-do="save"]').addEventListener('click', () => saveImage(image));
  find('[data-do="copy"]').addEventListener('click', (event) => copyText(event.target));
  find('[data-do="remove"]').addEventListener('click', () => {
    resetPhoto();
    redraw();
  });
  field('photo').addEventListener('change', (event) => choosePhoto(event.target.files[0]));
  find('form').addEventListener('input', ({ target }) => {
    if (['photo', 'text'].includes(target.name)) return;
    if (target.name === 'zoom') state.frame.zoom = Number(target.value);
    redraw();
  });
  dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
  dragPhoto(find('canvas'), () => find('.sk-view').classList.contains('sk-drag'), state, redraw);
}

const readPhotos = () => fetch(PHOTO_FILE).then((answer) => answer.json()).catch(() => ({}));

// posts: the file of the competition. key: the event, such as TRA-Men. id: the athlete.
export async function openPost(posts, key, id) {
  const photos = await readPhotos();
  if (!dialog) create();
  state.entry = entryOf(posts, key, id);
  state.card = { ...posts.athletes[id], photos: photos[id] };
  resetPhoto();
  const measures = measuresOf(state.entry);
  find('h2').textContent = fullName(state.card);
  find('[data-part="measure"]').innerHTML = choice('measure', measures);
  find(`input[value="${measures[0].id}"]`).checked = true;
  find('input[value="post"]').checked = true;
  find('input[value="flight"]').checked = true;
  field('text').value = `${state.entry.text}\n\n${posts.ending}`;
  dialog.showModal();
  await redraw();
}
