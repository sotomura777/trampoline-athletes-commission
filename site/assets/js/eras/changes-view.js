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

// the reason of a change: the one the federation gave, our own reading said as such, or none found
function whyHTML(why) {
  if (!why) return '';
  if (why.none) return `<p class="ch-why"><b>Why?</b> We found no official reason. ${esc(why.none === true ? '' : why.none)}</p>`;
  return `<p class="ch-why"><b>Why?</b> ${esc(why.text)} <small>${sourceHTML(why.source)}</small></p>`;
}

// how the judges' marks of a real pass become its execution score
const MIDDLE_THREE = { average2: 'average of the three, times 2', sum: 'the three added up' };
function marksHTML({ who, judges, rule, E, D, total, how, effect }) {
  const order = judges.map((value, i) => [value, i]).sort((a, b) => a[0] - b[0]);
  const out = [order[0][1], order.at(-1)[1]];
  const five = judges.map((value, i) => (out.includes(i) ? `<s>${value.toFixed(1)}</s>` : `<b>${value.toFixed(1)}</b>`)).join('');
  return `<div class="mk"><p class="mk-how">${esc(how)}</p><p class="mk-who">${esc(who)}</p><div class="mk-judges">${five}</div>
    <p class="mk-rule">Highest and lowest out, ${MIDDLE_THREE[rule]}</p>
    <div class="ch-routine"><div><span><b>${E.toFixed(1)}</b>execution</span><span><b>${D.toFixed(1)}</b>difficulty</span>
    <span class="ch-total"><b>${total.toFixed(1)}</b>total</span></div></div><p class="mk-effect">${esc(effect)}</p></div>`;
}

function changesHTML(era) {
  const rows = CHANGES[era].map(({ year, easy, why, detail }) => {
    const more = detail ? detailHTML(detail) : '';
    return `<li><b>${year}</b><div><p class="ch-easy">${esc(easy)}</p>${whyHTML(why)}${more}</div></li>`;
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
