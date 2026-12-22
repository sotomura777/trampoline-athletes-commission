import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';
// the scripts of the eras page are plain scripts, so they are run together as the page does
const read = (name) => readFileSync(new URL(`../site/assets/js/eras/${name}.js`, import.meta.url), 'utf8');
const names = '({ ERAS, CHANGES, SOURCE, changesHTML })';
const page = { document: { addEventListener() {} }, esc: (text) => String(text) };
const { ERAS, CHANGES, SOURCE, changesHTML } = vm.runInNewContext(
  `${read('story')}\n${read('changes')}\n${read('changes-view')}\n${names}`,
  page,
);
const details = Object.values(CHANGES).flat().filter((change) => change.detail).map((change) => change.detail);

test('every era tells what changed, in order and inside its years', () => {
  for (const era of ERAS) {
    const years = CHANGES[era.id].map((change) => change.year);
    assert.deepEqual([...years], [...years].sort((a, b) => a - b), era.id);
    assert.ok(years[0] >= era.from && years.at(-1) <= (Number(era.to) || 9999), era.id);
  }
});

test('every technical detail says where it was read', () => {
  for (const detail of details) {
    assert.ok(detail.sources.length && detail.sources.every((key) => SOURCE[key]));
    assert.equal(Boolean(detail.before), Boolean(detail.after));
  }
});

test('the marks of every example add up to the score', () => {
  const examples = details.flatMap((detail) => detail.examples || []);
  assert.ok(examples.length);
  for (const [who, marks, total] of examples) {
    const sum = Object.values(marks).reduce((a, b) => a + b, 0);
    assert.ok(Math.abs(sum - total) < 0.001, `${who}: ${sum}`);
  }
});

test('time of flight is explained in one easy sentence and in detail', () => {
  const html = changesHTML('hangtime');
  assert.match(html, /Time of flight now counts/);
  assert.match(html, /<details><summary>Technical detail/);
});
