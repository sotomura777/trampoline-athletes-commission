// The share window as HTML: the preview, the choices of each card and the buttons.
import { CARDS } from './cards.js';
import { EXPORT_SCALE, HEIGHT, WIDTH } from './kit.js';

const tabs = Object.entries(CARDS)
  .map(([id, kind]) => `<label><input type="radio" name="card" value="${id}"><span>${kind.name}</span></label>`)
  .join('');

export const MARKUP = `
  <form class="sk-form" method="dialog">
    <div class="sk-view"><canvas width="${WIDTH * EXPORT_SCALE}" height="${HEIGHT * EXPORT_SCALE}" role="img"></canvas></div>
    <div class="sk-side">
      <button class="sk-close" type="submit" aria-label="Close">×</button>
      <h2></h2>
      <fieldset class="sk-tabs" aria-label="Card">${tabs}</fieldset>
      <label class="sk-field" data-for="number flight"><span>What to show</span><select name="moment"></select></label>
      <label class="sk-field" data-for="pair"><span>Result</span><select name="pair"></select></label>
      <label class="sk-field" data-for="ownpair"><span>With</span>
        <input name="partner" list="sk-partners" autocomplete="off"><datalist id="sk-partners"></datalist></label>
      <div class="sk-own" data-for="own">
        <label class="sk-field"><span>Measure</span><select name="measure"></select></label>
        <label class="sk-field" data-typed><span>Value</span>
          <input name="value" inputmode="decimal" maxlength="6" autocomplete="off"></label>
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
        qualifications of the World Championships and European Championships. Each best belongs to one period of the rules.
        Something missing? Use "Fix or add data".
        A first final or medal is the first one in our results.</p>
    </div>
  </form>`;
