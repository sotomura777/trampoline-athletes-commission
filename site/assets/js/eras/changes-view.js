// "What changed" on the data page of an era: one easy sentence per change, the technical detail opens under it.
const MEASURE = { D: 'difficulty', E: 'execution', T: 'time of flight', H: 'displacement' };

function sourceHTML(key) {
  const [name, address] = SOURCE[key];
  return address ? `<a href="${address}" target="_blank" rel="noopener">${esc(name)}</a>` : esc(name);
}

// a real routine, mark by mark, so the reader sees what each era adds to the score
function exampleHTML([who, marks, total]) {
  const parts = Object.entries(marks).map(([letter, value]) => `<span><b>${value}</b>${MEASURE[letter]}</span>`);
  return `<div class="ch-routine"><p>${esc(who)}</p><div>${parts.join('')}<span class="ch-total"><b>${total}</b>total</span></div></div>`;
}

function detailHTML(detail) {
  const { before, after, notes = [], examples = [], sources } = detail;
  const pair = before ? `<dl><dt>Before</dt><dd>${esc(before)}</dd><dt>After</dt><dd>${esc(after)}</dd></dl>` : '';
  const list = notes.length ? `<ul>${notes.map(note => `<li>${esc(note)}</li>`).join('')}</ul>` : '';
  const read = `<p class="ch-source">Source: ${sources.map(sourceHTML).join(' · ')}</p>`;
  return `<details><summary>Technical detail</summary>${pair}${list}${examples.map(exampleHTML).join('')}${read}</details>`;
}

function changesHTML(era) {
  const rows = CHANGES[era].map(({ year, easy, detail }) => {
    const more = detail ? detailHTML(detail) : '';
    return `<li><b>${year}</b><div><p class="ch-easy">${esc(easy)}</p>${more}</div></li>`;
  });
  return `<section class="ch"><h2>What changed</h2>
    <button type="button" class="ch-all" aria-pressed="false">Show all the technical detail</button>
    <ol>${rows.join('')}</ol></section>`;
}

document.addEventListener('click', event => {
  const button = event.target.closest('.ch-all');
  if (!button) return;
  const open = button.getAttribute('aria-pressed') !== 'true';
  button.setAttribute('aria-pressed', open);
  button.textContent = open ? 'Hide the technical detail' : 'Show all the technical detail';
  button.closest('.ch').querySelectorAll('details').forEach(detail => (detail.open = open));
});
