// node --test tests/*.mjs : the vote of the All-Europe Teams, from the ballot to the teams, with a real SQLite database
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { handle, SCHEMA } from '../worker/awards.js';
import { LIMITS, checkVote, stateOf, teamsOf } from '../worker/awards_rules.js';

const nominees = JSON.parse(readFileSync(new URL('../site/data/all_europe.json', import.meta.url)));
const config = { ...nominees, voting: { opens: '2027-01-10T00:00:00Z', closes: '2027-01-31T23:59:59Z' } };
const DURING = Date.parse('2027-01-20T12:00:00Z');
const AFTER = Date.parse('2027-02-01T00:00:00Z');
const MEN = 'Men Individual';
const ids = config.disciplines[0].events.find(event => event.id === MEN).nominees.map(one => one.id);
const device = letter => letter.repeat(32);

// the same few calls of openDatabase in worker/store.js, which only runs inside Cloudflare
function newDatabase() {
  const sqlite = new DatabaseSync(':memory:');
  const statement = (text, values = []) => ({
    bind: (...next) => statement(text, next),
    first: () => sqlite.prepare(text).all(...values)[0] ?? null,
    all: () => sqlite.prepare(text).all(...values),
    run: () => sqlite.prepare(text).run(...values).changes,
  });
  SCHEMA.forEach(text => sqlite.exec(text));
  return { prepare: text => statement(text) };
}

async function call(db, path, { body, headers, now = DURING } = {}) {
  const options = body ? { method: 'POST', body: JSON.stringify(body), headers } : { headers };
  const response = await handle(new Request(`https://site.test/api/awards${path}`, options), db, {}, config, now);
  return { status: response.status, body: await response.json() };
}
const vote = (db, letter, picks, more) => call(db, '', { body: { token: device(letter), event: MEN, picks }, ...more });
const teams = async db => (await call(db, '/teams', { now: AFTER })).body.events[MEN];

test('the vote only accepts five different nominees, between its days', () => {
  const body = { token: device('a'), event: MEN, picks: ids.slice(0, 5) };
  const check = (change, now = DURING) => checkVote(config, { ...body, ...change }, now);
  assert.equal(check({}), null);
  assert.match(check({ picks: ids.slice(0, 4) }), /exactly 5/);
  assert.match(check({ picks: [...ids.slice(0, 4), ids[0]] }), /twice/);
  assert.match(check({ picks: [...ids.slice(0, 4), '1'] }), /not a nominee/);
  assert.match(check({ event: 'Men Team' }), /Unknown/);
  assert.match(check({ token: 'x' }), /key/);
  assert.match(check({}, Date.parse('2027-01-09T23:00:00Z')), /not open/);
  assert.match(check({}, AFTER), /closed/);
  assert.equal(stateOf({ opens: null, closes: null }, DURING), 'undecided');
});

test('the most voted five are the first team and the next five the second', async () => {
  const db = newDatabase();
  await vote(db, 'a', ids.slice(5, 10));
  await vote(db, 'b', ids.slice(5, 10));
  await vote(db, 'c', ids.slice(0, 5));
  assert.deepEqual(await teams(db), [ids.slice(5, 10), ids.slice(0, 5)]);
});

test('with the same votes the power ranking decides, and who has no votes is in no team', () => {
  const votes = { [ids[3]]: 2, [ids[1]]: 2, [ids[7]]: 5 };
  assert.deepEqual(teamsOf(config, MEN, votes), [[ids[7], ids[1], ids[3]], []]);
});

test('voting again from the same device changes the vote', async () => {
  const db = newDatabase();
  await vote(db, 'a', ids.slice(0, 5));
  await vote(db, 'a', ids.slice(5, 10));
  assert.deepEqual(await teams(db), [ids.slice(5, 10), []]);
  const own = await call(db, '/mine', { headers: { 'x-voter-token': device('a') } });
  assert.deepEqual(own.body.votes, { [MEN]: ids.slice(5, 10) });
  assert.deepEqual((await call(db, '/mine', { headers: { 'x-voter-token': device('b') } })).body.votes, {});
});

test('nobody sees the count before the vote closes', async () => {
  const db = newDatabase();
  await vote(db, 'a', ids.slice(0, 5));
  const early = await call(db, '/teams');
  assert.equal(early.status, 403);
  assert.equal(early.body.events, undefined);
});

test('one place has a limit of new devices a day, and another site cannot vote', async () => {
  const db = newDatabase();
  const key = number => number.toString(16).padStart(32, '0');
  const send = number => call(db, '', { body: { token: key(number), event: MEN, picks: ids.slice(0, 5) } });
  for (let number = 0; number < LIMITS.newDevicesPerDay; number += 1) assert.equal((await send(number)).status, 200);
  assert.equal((await send(999)).status, 429);
  assert.equal((await send(0)).status, 200);
  assert.equal((await vote(db, 'a', ids.slice(0, 5), { headers: { origin: 'https://other.test' } })).status, 403);
});
