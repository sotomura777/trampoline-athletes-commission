import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

// the scripts of the eras pages are plain scripts, so they are run together as each page does
const read = (name) => readFileSync(new URL(`../site/assets/js/eras/${name}.js`, import.meta.url), 'utf8');
const names = '({ ERAS, DATA, CHANGES, SOURCE, changesHTML, dataHTML, tally })';
const load = (...files) => {
  const code = ['facts', ...files, 'changes-view', 'data-draw'].map(read).join('\n');
  return vm.runInNewContext(`${code}\n${names}`, { document: { addEventListener() {} } });
};
const pages = {
  trampoline: load('story', 'data', 'changes'),
  'double mini': load('double-mini', 'double-mini-changes'),
  tumbling: load('tumbling', 'tumbling-changes'),
};

for (const [discipline, { ERAS, DATA, CHANGES, SOURCE, dataHTML }] of Object.entries(pages)) {
  const changes = Object.values(CHANGES).flat();
  const details = changes.filter((change) => change.detail).map((change) => change.detail);

  test(`${discipline}: every era tells what changed and who won, in order and inside its years`, () => {
    for (const era of ERAS) {
      for (const list of [CHANGES[era.id], DATA[era.id].titles]) {
        const years = list.map((item) => item.year);
        assert.deepEqual([...years], [...years].sort((a, b) => a - b), era.id);
        assert.ok(years[0] >= era.from && years.at(-1) <= (Number(era.to) || 9999), era.id);
      }
    }
  });

  test(`${discipline}: every technical detail and every reason says where it was read`, () => {
    for (const detail of details) {
      assert.ok(detail.sources.length && detail.sources.every((key) => SOURCE[key]));
      assert.equal(Boolean(detail.before), Boolean(detail.after));
    }
    for (const { why, easy } of changes) assert.ok(!why || why.none || SOURCE[why.source], easy);
  });

  test(`${discipline}: the marks of every example add up to the score`, () => {
    const examples = details.flatMap((detail) => detail.examples || []);
    assert.ok(examples.length);
    for (const [who, marks, total] of examples) {
      const sum = Object.values(marks).reduce((a, b) => a + b, 0);
      assert.ok(Math.abs(sum - total) < 0.001, `${who}: ${sum}`);
    }
  });

  test(`${discipline}: the judges' marks give the execution shown`, () => {
    for (const { marks } of Object.values(DATA)) {
      if (!marks) continue;
      const middle = [...marks.judges].sort((a, b) => a - b).slice(1, 4).reduce((a, b) => a + b, 0);
      const execution = marks.rule === 'sum' ? middle : (middle / 3) * 2;
      assert.ok(Math.abs(execution - marks.E) < 0.051, `${marks.who}: ${execution}`);
      assert.ok(Math.abs(marks.E + marks.D - marks.total) < 0.001, marks.who);
    }
  });

  test(`${discipline}: every era page is drawn whole`, () => {
    ERAS.forEach((era, k) => assert.doesNotMatch(dataHTML(era, k), /undefined|NaN|\[object/, era.id));
  });
}

test('a change without an official reason says so', () => {
  assert.match(pages.tumbling.changesHTML('tum-double'), /We found no official reason/);
});

test('the records of trampoline are the highest official marks of full routines', () => {
  const { DATA, dataHTML, ERAS } = pages.trampoline;
  const record = (era, measure) => DATA[era].records.find(([key]) => key === measure).slice(1);
  assert.deepEqual([...record('allout', 'score')], ['57.21', 'Bryony Page, Birmingham 2023', '63.42', 'Ivan Litvinovich, Paris 2024']);
  assert.equal(record('allout', 'D')[2], '18.5');
  assert.equal(record('hangtime', 'T')[2], '18.405');
  assert.match(dataHTML(ERAS.find((era) => era.id === 'hangtime'), 2), /Full routines only/);
});

test('the beds of trampoline are told with every width of the timeline of the rules', () => {
  const beds = Object.values(pages.trampoline.CHANGES).flat().filter((change) => change.detail?.sources?.includes('beds'));
  const widths = beds.map(({ detail }) => `${detail.before} ${detail.after}`).join(' ').match(/\d+(×\d+)? mm/g);
  assert.deepEqual([...new Set(widths)], ['45 mm', '13 mm', '6 mm', '6×4 mm', '4×4 mm']);
});

test('time of flight is explained in one easy sentence and in detail', () => {
  const html = pages.trampoline.changesHTML('hangtime');
  assert.match(html, /Time of flight now counts/);
  assert.match(html, /<details><summary>Technical detail/);
});

test('the athletes with most titles are the known ones', () => {
  const top = (page, era, side) => pages[page].tally(era, side).top.map((a) => `${a.name} ${a.sum}`);
  assert.deepEqual([...top('double mini', 'dmt-bigbang', 'men')], ['Mikhail Zalomin 8']);
  assert.deepEqual([...top('tumbling', 'tum-thirty', 'women')], ['Anna Korobeinikova 8']);
});

test('the European champions of 2012 are the ones in the official result book, and none is missing', () => {
  const titles = (page) => Object.values(pages[page].DATA).flatMap((era) => era.titles);
  const europeans2012 = (page) => titles(page).find((title) => title.year === 2012 && title.kind === 'E');
  const doubleMini = europeans2012('double mini');
  assert.deepEqual([...doubleMini.women, ...doubleMini.men], ['Svetlana Balandina, RUS', 'André Pocinho, POR']);
  const tumbling = europeans2012('tumbling');
  assert.deepEqual([...tumbling.women, ...tumbling.men],
    ['Rachael Letsche, GBR', 'Anna Korobeinikova, RUS', 'Andrey Krylov, RUS']);
  for (const page of ['double mini', 'tumbling']) {
    assert.ok(titles(page).every((title) => title.women && title.men), page);
  }
});

test('every link to the news of World Gymnastics has the full number, because the short one opens an empty page', () => {
  const links = Object.values(pages.tumbling.SOURCE).map((source) => source[1]).filter((link) => link?.includes('urlNews='));
  assert.ok(links.length);
  for (const link of links) assert.match(link, /urlNews=\d{6,}$/);
});
