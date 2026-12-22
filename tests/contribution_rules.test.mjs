// node --test tests/*.mjs : checks of one contribution before it is saved
import test from 'node:test';
import assert from 'node:assert/strict';
import { checkContribution, looksAutomatic } from '../worker/contribution_rules.js';

const base = { kind: 'correction', message: 'My score in Baku 2021 is wrong.', page: '/athlete?id=30376' };

test('a correction without name or email is accepted', () => {
  const { error, value } = checkContribution(base);
  assert.equal(error, undefined);
  assert.equal(value.email, '');
  assert.equal(value.page, '/athlete?id=30376');
});
test('unknown fields are never saved', () => {
  assert.equal('status' in checkContribution({ ...base, status: 'accepted' }).value, false);
});
test('an empty message, an unknown kind or a broken email is refused', () => {
  assert.match(checkContribution({ ...base, message: ' ' }).error, /more/);
  assert.match(checkContribution({ ...base, kind: 'other' }).error, /Choose/);
  assert.match(checkContribution({ ...base, email: 'pedro' }).error, /email/);
  assert.match(checkContribution(null).error, /Nothing/);
});
test('a text over the limit is refused', () => {
  assert.match(checkContribution({ ...base, message: 'a'.repeat(3001) }).error, /too long/);
});
test('the page is always a path of this site', () => {
  assert.equal(checkContribution({ ...base, page: 'https://example.com' }).value.page, '');
  assert.equal(checkContribution({ ...base, page: '//example.com' }).value.page, '');
});
test('the hidden field gives bots away', () => {
  assert.equal(looksAutomatic({ ...base, website: 'x' }), true);
  assert.equal(looksAutomatic(base), false);
});
test('an opinion from /submit is accepted without a name, a topic or a source', () => {
  const { error, value } = checkContribution({ kind: 'opinion', message: 'We need more World Cups.', page: '/submit' });
  assert.equal(error, undefined);
  assert.equal(value.kind, 'opinion');
  assert.equal(value.name, '');
});
