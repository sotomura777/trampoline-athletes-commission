// The G, drawn as springs as long as the load, and what you would weigh at the bottom of the bed.
import { safe } from '../words.js';

const TURNS_FOR_EACH_G = 5;
const MORE = 0.4; // "more than 9" is drawn a little longer than 9

function coil(length, whole) {
  const turns = Math.round(length * TURNS_FOR_EACH_G);
  const step = ((length / whole) * 940) / turns;
  let path = 'M0 17';
  for (let i = 0; i < turns; i++) path += `C${i * step + step * 0.9} -8 ${i * step + step * 1.1} 42 ${(i + 1) * step} 17`;
  return path;
}

export function springs(loads) {
  const long = ({ g, more }) => g + (more ? MORE : 0);
  const whole = Math.max(...loads.map(long));
  const row = (load) => `<p class="${load.more ? 'bf-us' : ''}">
    <span>${safe(load.name)}<i>${load.g}${load.more ? '+' : ''} G</i></span>
    <svg viewBox="0 0 940 34" preserveAspectRatio="none" aria-hidden="true"><path d="${coil(long(load), whole)}" fill="none"
      stroke="currentColor" stroke-width="${load.more ? 5 : 3.5}" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg></p>`;
  return `<div class="bf-springs">${loads.map(row).join('')}</div>`;
}

export const scale = `<label class="bf-weigh">If you weigh <b>60 kg</b><input type="range" min="25" max="120" value="60"></label>
  <p class="bf-answer" aria-live="polite">down there you weigh <b></b></p>`;

export function startScale(band, { loads }) {
  const { g } = loads.find((load) => load.more);
  const kilos = band.querySelector('input');
  const weigh = () => {
    band.querySelector('.bf-weigh b').textContent = `${kilos.value} kg`;
    band.querySelector('.bf-answer b').textContent = `${(Number(kilos.value) * g).toLocaleString('en')} kg`;
  };
  kilos.addEventListener('input', weigh);
  weigh();
}
