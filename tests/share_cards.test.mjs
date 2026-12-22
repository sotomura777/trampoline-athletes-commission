import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
// the site folder has no package.json, so the module is read as text
const source = readFileSync(new URL('../site/assets/js/share-cards/choices.js', import.meta.url), 'utf8');
const choices = await import(`data:text/javascript,${encodeURIComponent(source)}`);
const readData = (name) => JSON.parse(readFileSync(new URL(`../site/data/${name}`, import.meta.url), 'utf8'));
const data = readData('share_cards.json');
for (const gender of ['female', 'male']) {
  for (const [wgId, bests] of Object.entries(readData(`share_card_bests/${gender}.json`))) data.athletes[wgId].bests = bests;
}
const gabriel = Object.assign(data.athletes['68540'], readData('share_cards/68540.json'));

test('the select screen shows the record and then the best score', () => {
  assert.deepEqual(choices.headlineStats(gabriel, data.metrics).map((stat) => stat.value), ['24.3', '65.90']);
});

test('a new result is a personal best only when it beats the one we hold', () => {
  const typed = (value) => choices.ownResult({ measure: 'score', value, event: 'World Cup 2027' }, gabriel, data);
  assert.equal(typed('66,2').label, 'New personal best');
  assert.equal(typed('66,2').value, '66.20');
  assert.equal(typed('60').label, 'New result');
  for (const wrong of ['', 'abc', '0', '1000', '<b>']) assert.equal(typed(wrong), null);
});

test('a place typed by the athlete is written in words of the sport', () => {
  assert.equal(choices.ownResult({ measure: 'place', value: '2', event: '' }, gabriel, data).value, '2nd');
});

test('rivals have the same gender, discipline and rules', () => {
  const rivals = choices.rivalsOf('68540', data);
  assert.ok(rivals.length > 10);
  assert.ok(rivals.every((rival) => rival.card.gender === 'male' && rival.id !== '68540'));
  assert.equal(new Set(rivals.map((rival) => rival.label)).size, rivals.length);
  const old = structuredClone(gabriel);
  old.bests.TRA.era = { score: '2017–2024', difficulty: '2013–2024', execution: '2013–2016', time_of_flight: 'before' };
  assert.deepEqual(choices.sharedMeasures(gabriel, old, data), []);
});

test('file names have no accents or spaces', () => {
  assert.equal(choices.fileName({ first: 'Zoé', last: 'De Sá' }, 'number'), 'zoe-de-sa-number.png');
});

test('an athlete can say they are in the final before it happens', () => {
  const moment = choices.ownResult({ measure: 'final', value: '', event: 'World Cup 2027' }, gabriel, data);
  assert.deepEqual([moment.label, moment.value], ['Into the final', 'Top 8']);
});

test('the partner of a mixed pair is drawn as the other gender when we do not know them', () => {
  const mixed = { caption: "mixed synchronised trampoline", partner: { id: '0', first: 'A', last: 'B' } };
  assert.equal(choices.withPartnerGender(mixed, gabriel, data).partner.gender, 'female');
});
