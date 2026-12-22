import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as choices from '../site/assets/js/share-cards/post-choices.js';

const single = {
  wg_id: 7, kind: 'result', discipline: 'TRA', label: 'Qualification', value: '20th', caption: "men's trampoline, 57.20 points",
  event: 'World Cup 2026, Cottbus', score: '57.20', score_caption: 'points in qualification', first: 'score',
};
const pair = {
  wg_id: 7, discipline: 'TRA', label: 'Gold medal', value: '1st', caption: 'mixed synchronised trampoline', partner: { id: '8' },
};
const posts = { athletes: { 7: { first: 'Ana', last: 'Silva', country: 'POR' } }, events: { 'TRA-Men': [single], 'SYN-Mixed': [pair] } };

test('the score comes first when the athlete stopped in qualification', () => {
  assert.deepEqual(choices.measuresOf(single).map(({ id }) => id), ['score', 'place']);
  const moment = choices.momentOf(single, 'score');
  assert.deepEqual([moment.value, moment.caption], ['57.20', "points in qualification, men's trampoline"]);
});

test('a pair has one image and shows only the place', () => {
  assert.deepEqual(choices.looksOf(pair), ['pair']);
  assert.deepEqual(choices.measuresOf(pair).map(({ id }) => id), ['place']);
});

test('each athlete is found in the event of the page', () => {
  assert.deepEqual(choices.peopleOf(posts, 'TRA-Men'), [{ id: '7', label: 'Ana Silva (POR)' }]);
  assert.deepEqual(choices.peopleOf(posts, 'DMT-Women'), []);
  assert.equal(choices.entryOf(posts, 'SYN-Mixed', '7'), pair);
});
