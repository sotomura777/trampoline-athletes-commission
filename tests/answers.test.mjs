// node --test tests/*.mjs : answers to the open questions, from the form to the count on the page, with a real SQLite database
import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { handle, SCHEMA } from '../worker/contributions.js';

const KEY = 'only-for-this-test';
const ENV = { INBOX_KEY: KEY };
const ANSWER = {
  kind: 'answer', question: 'worlds-2001-synchro', right_value: 'Nuno Lico', message: 'I was there.', page: '/questions',
};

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

async function call(db, path, body, key) {
  const headers = key ? { authorization: `Bearer ${key}` } : {};
  const options = body && { method: 'POST', body: JSON.stringify(body), headers };
  const request = new Request(`https://site.test/api/contributions${path}`, options);
  const response = await handle(request, db, ENV);
  return { status: response.status, body: await response.json() };
}

const counts = async db => (await call(db, '/answers')).body.answers;
async function list(db) {
  const request = new Request('https://site.test/api/contributions', { headers: { authorization: `Bearer ${KEY}` } });
  return (await handle(request, db, ENV)).json();
}

test('an answer reaches the inbox and is counted on the page', async () => {
  const db = newDatabase();
  assert.equal((await call(db, '', { ...ANSWER, may_thank: true, name: 'Ana' })).status, 200);
  assert.deepEqual(await counts(db), { 'worlds-2001-synchro': 1 });
  const { items: [item] } = await list(db);
  assert.equal(item.right_value, 'Nuno Lico');
  assert.equal(item.may_thank, 1);
});
test('the page never gets what people wrote', async () => {
  const db = newDatabase();
  await call(db, '', { ...ANSWER, name: 'Ana', email: 'ana@example.com' });
  assert.deepEqual((await call(db, '/answers')).body, { answers: { 'worlds-2001-synchro': 1 } });
  assert.equal((await call(db, '')).status, 401);
});
test('an answer to a question that does not exist is refused', async () => {
  const db = newDatabase();
  assert.equal((await call(db, '', { ...ANSWER, question: 'other' })).status, 400);
  assert.equal((await call(db, '', { ...ANSWER, question: undefined })).status, 400);
  assert.deepEqual(await counts(db), {});
});
test('a declined answer stops counting, once, and counts again when it goes back', async () => {
  const db = newDatabase();
  await call(db, '', ANSWER);
  await call(db, '', ANSWER);
  const status = next => call(db, '/status', { id: 1, status: next }, KEY);
  await status('declined');
  await status('declined');
  assert.deepEqual(await counts(db), { 'worlds-2001-synchro': 1 });
  await status('accepted');
  assert.deepEqual(await counts(db), { 'worlds-2001-synchro': 2 });
  await status('declined');
  await status('erase');
  assert.deepEqual(await counts(db), { 'worlds-2001-synchro': 1 });
});
test('the other contributions work as before', async () => {
  const db = newDatabase();
  assert.equal((await call(db, '', { kind: 'feedback', message: 'I like it.', page: '/' })).status, 200);
  assert.deepEqual(await counts(db), {});
  assert.equal((await call(db, '/status', { id: 1, status: 'declined' }, KEY)).status, 200);
  assert.equal((await list(db)).items[0].may_thank, null);
});
