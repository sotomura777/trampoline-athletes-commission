// The body in the air: seven bands that explain the sport with comparisons, from /data/body_facts.json, each with a drawing that moves.
import { chips, safe } from './words.js';
import { ageList, startAges } from './body/ages.js';
import { startFall } from './body/fall.js';
import { startHeight } from './body/height.js';
import { scale, springs, startScale } from './body/load.js';
import { startPush } from './body/push.js';
import { startRace } from './body/race.js';
import { startSpin } from './body/spin.js';

const canvas = (label) => `<canvas role="img" aria-label="${label}"></canvas>`;

// id → the colour of the band, its picture, what starts it and, in some, a control under the text or a class
const BANDS = {
  height: {
    look: 'bf-sky bf-tall',
    start: startHeight,
    picture: () => canvas('A gymnast jumping, to scale, beside a giraffe and a double-decker bus'),
    control: ({ heights }) => chips(heights.map(({ button }, i) => [String(i), safe(button)]), '0', 'Whose jump'),
  },
  load: { look: 'bf-peach', start: startScale, picture: ({ loads }) => springs(loads), control: () => scale },
  push: { look: 'bf-rose', start: startPush, picture: () => canvas('Thirteen people in a pyramid, pressing down one trampoline') },
  race: {
    look: 'bf-lilac bf-wide', start: startRace, picture: () => canvas('Two lines of time: ten jumps and the 200 metres'),
    control: () => '<button class="bf-go" type="button">Race in real time</button>',
  },
  speed: { look: 'bf-sun', start: startFall, picture: () => canvas('A gymnast falls past the sign of a 30 zone, with a radar') },
  spin: { look: 'bf-sky', start: startSpin, picture: () => canvas('A record and a gymnast, turning at their real speed') },
  ages: { look: 'bf-rose bf-wide', start: startAges, picture: ({ ages }) => canvas('Line of ages') + ageList(ages) },
};

function detail({ detail: paragraphs, sources }) {
  const links = sources.map(({ name, url }) => `<a href="${safe(url)}" target="_blank" rel="noopener">${safe(name)}</a>`);
  return `<details class="ft-more"><summary>The detail</summary>${paragraphs.map((text) => `<p>${safe(text)}</p>`).join('')}
    <p class="ft-source">Sources: ${links.join('. ')}.</p></details>`;
}

function band(panel, data) {
  const { look, picture, control } = BANDS[panel.id];
  const { title, text } = panel.title ? panel : data.heights[0];
  const wide = look.includes('bf-wide');
  return `<article class="bf-band ${look}"><div class="bf-say"><h2>${safe(title)}</h2>
    <p class="bf-text" aria-live="polite">${safe(text)}</p>${control ? control(data) : ''}
    ${panel.hint ? `<p class="bf-hint">${safe(panel.hint)}</p>` : ''}${wide ? '' : detail(panel)}</div>
    ${picture(data)}${wide ? detail(panel) : ''}</article>`;
}

export function drawBody(root, data) {
  root.innerHTML = data.panels.map((panel) => band(panel, data)).join('');
  const stages = data.panels.map(({ id }, i) => BANDS[id].start(root.children[i], data));
  document.fonts.ready.then(() => stages.forEach((stage) => stage?.paint(0))); // the drawings that rest have words too
}
