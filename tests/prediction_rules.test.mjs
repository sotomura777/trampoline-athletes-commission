// node --test tests/*.mjs : checks of one prediction, with the real contests.json
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checkPrediction, summarise } from '../worker/prediction_rules.js';

const config = JSON.parse(readFileSync(new URL('../worker/contests.json', import.meta.url)));
const before = Date.parse('2027-01-01T00:00:00Z');
const eight = config.cands.TM.slice(0, 8);
const base = { token: 'a'.repeat(32), contest: 'ev18659', category: 'TM', kind: 'top8', picks: eight };

test('a full top 8 before the competition is accepted', () => {
  assert.equal(checkPrediction(config, base, before), null);
});
test('picks lock when the competition starts', () => {
  assert.match(checkPrediction(config, base, Date.parse('2027-05-28T00:00:01Z')), /locked/);
});
test('a top 8 needs 8 different athletes from the list', () => {
  assert.match(checkPrediction(config, { ...base, picks: eight.slice(0, 7) }, before), /exactly 8/);
  assert.match(checkPrediction(config, { ...base, picks: [...eight.slice(0, 7), eight[0]] }, before), /twice/);
  assert.match(checkPrediction(config, { ...base, picks: [...eight.slice(0, 7), '1'] }, before), /not on the list/);
});
test('the series champion is one athlete', () => {
  const p = { ...base, contest: 'wcs2027', kind: 'champion', picks: [eight[0]] };
  assert.equal(checkPrediction(config, p, before), null);
});
test('the European Games accept only athletes of European federations', () => {
  const eg = Object.keys(config.contests).find(k => config.contests[k].europe);
  const outside = config.cands.TM.find(id => !config.candsEU.TM.includes(id));
  const p = { ...base, contest: eg, kind: 'finalists', picks: [...config.candsEU.TM.slice(0, 7), outside] };
  assert.match(checkPrediction(config, p, before), /not on the list/);
});
test('a device needs a valid key', () => {
  assert.match(checkPrediction(config, { ...base, token: 'x' }, before), /key/);
});
test('summary counts people per athlete', () => {
  const s = summarise([{ category: 'TM', kind: 'top8', picks: '["1","2"]' }, { category: 'TM', kind: 'top8', picks: '["1"]' }]);
  assert.equal(s.counts.TM.top8['1'], 2);
  assert.equal(s.players['TM|top8'], 2);
});
