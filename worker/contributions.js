// Corrections, new data and feedback sent by athletes and by the community.
// Anyone can send. Reading needs the key of the commission: the server only knows its SHA-256 hash (INBOX_KEY_HASH).
import { LIMITS, STATUSES, checkContribution, looksAutomatic } from './contribution_rules.js';
import { fromAnotherSite, placeOfToday, readBody, reply, sha256 } from './http.js';

export const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS contributions (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, message TEXT NOT NULL,
     right_value TEXT NOT NULL, source TEXT NOT NULL, name TEXT NOT NULL, email TEXT NOT NULL, page TEXT NOT NULL,
     subject TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'new', created_at TEXT NOT NULL)`,
  'CREATE TABLE IF NOT EXISTS rate (place_day TEXT PRIMARY KEY, day TEXT NOT NULL, sent INTEGER NOT NULL)',
];
const FIELDS = ['kind', 'message', 'right_value', 'source', 'name', 'email', 'page', 'subject'];

function withinLimits(db, place, day) {
  db.prepare('DELETE FROM rate WHERE day < ?').bind(day).run();
  const today = db.prepare('SELECT COALESCE(SUM(sent), 0) AS sent FROM rate').first().sent;
  const here = db.prepare('SELECT sent FROM rate WHERE place_day = ?').bind(place).first()?.sent || 0;
  if (today >= LIMITS.perDay || here >= LIMITS.perPlacePerDay) return false;
  db.prepare(`INSERT INTO rate (place_day, day, sent) VALUES (?, ?, 1)
    ON CONFLICT(place_day) DO UPDATE SET sent = sent + 1`).bind(place, day).run();
  return true;
}

async function send(request, db) {
  if (fromAnotherSite(request)) return reply({ error: 'Not allowed.' }, 403);
  const body = await readBody(request, LIMITS.bodyBytes);
  if (looksAutomatic(body)) return reply({ ok: true });
  const { error, value } = checkContribution(body);
  if (error) return reply({ error }, 400);
  const now = new Date().toISOString();
  const day = now.slice(0, 10);
  if (!withinLimits(db, await placeOfToday(request, day), day)) {
    return reply({ error: 'We received a lot from here today. Please try again tomorrow.' }, 429);
  }
  db.prepare(`INSERT INTO contributions (${FIELDS.join(', ')}, created_at) VALUES (${FIELDS.map(() => '?').join(', ')}, ?)`)
    .bind(...FIELDS.map(field => value[field]), now).run();
  return reply({ ok: true });
}

async function hasKey(request, env) {
  const key = (request.headers.get('authorization') || '').replace(/^Bearer /, '');
  return key.length >= 32 && Boolean(env.INBOX_KEY_HASH) && (await sha256(key)) === env.INBOX_KEY_HASH;
}

function list(db) {
  return reply({ items: db.prepare('SELECT * FROM contributions ORDER BY id DESC LIMIT 1000').all() });
}

// Marks one contribution, or erases it for good (status "erase"), for example when someone asks for their data to be removed.
async function mark(request, db) {
  const body = await readBody(request, LIMITS.bodyBytes);
  if (!Number.isInteger(body?.id)) return reply({ error: 'Unknown contribution.' }, 400);
  if (body.status === 'erase') {
    db.prepare('DELETE FROM contributions WHERE id = ?').bind(body.id).run();
    return reply({ ok: true });
  }
  if (!STATUSES.includes(body.status)) return reply({ error: 'Unknown status.' }, 400);
  db.prepare('UPDATE contributions SET status = ? WHERE id = ?').bind(body.status, body.id).run();
  return reply({ ok: true });
}

export async function handle(request, db, env) {
  const route = `${request.method} ${new URL(request.url).pathname}`;
  if (route === 'POST /api/contributions') return send(request, db);
  if (!(await hasKey(request, env))) return reply({ error: 'This key does not open the inbox.' }, 401);
  if (route === 'GET /api/contributions') return list(db);
  if (route === 'POST /api/contributions/status') return mark(request, db);
  return reply({ error: 'Not found.' }, 404);
}
