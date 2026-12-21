// Predictions. Anonymous: no name, no email, no account (the owner's choice, 21/12).
// The key of the device is stored only as a SHA-256 hash.
import config from './contests.json';
import { fromAnotherSite, placeOfToday, readBody, reply, sha256 } from './http.js';
import { LIMITS, TOKEN, checkPrediction, summarise } from './prediction_rules.js';

export const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS predictions (token_hash TEXT NOT NULL, contest TEXT NOT NULL, category TEXT NOT NULL,
     kind TEXT NOT NULL, picks TEXT NOT NULL, updated_at TEXT NOT NULL, PRIMARY KEY (token_hash, contest, category, kind))`,
  `CREATE TABLE IF NOT EXISTS rate (place_day TEXT PRIMARY KEY, day TEXT NOT NULL, writes INTEGER NOT NULL,
     new_devices INTEGER NOT NULL)`,
];

function withinLimits(db, place, day, isNewDevice) {
  db.prepare('DELETE FROM rate WHERE day < ?').bind(day).run();
  const row = db.prepare('SELECT writes, new_devices FROM rate WHERE place_day = ?').bind(place).first();
  const writes = (row?.writes || 0) + 1;
  const newDevices = (row?.new_devices || 0) + (isNewDevice ? 1 : 0);
  if (writes > LIMITS.writesPerDay || newDevices > LIMITS.newDevicesPerDay) return false;
  db.prepare(`INSERT INTO rate (place_day, day, writes, new_devices) VALUES (?, ?, ?, ?)
    ON CONFLICT(place_day) DO UPDATE SET writes = excluded.writes, new_devices = excluded.new_devices`)
    .bind(place, day, writes, newDevices).run();
  return true;
}

async function save(request, db) {
  if (fromAnotherSite(request)) return reply({ error: 'Not allowed.' }, 403);
  const body = await readBody(request, LIMITS.bodyBytes);
  const error = checkPrediction(config, body, Date.now());
  if (error) return reply({ error }, 400);
  const now = new Date().toISOString();
  const day = now.slice(0, 10);
  const tokenHash = await sha256(body.token);
  const place = await placeOfToday(request, day);
  const known = db.prepare('SELECT 1 FROM predictions WHERE token_hash = ? LIMIT 1').bind(tokenHash).first();
  if (!withinLimits(db, place, day, !known)) return reply({ error: 'Too many predictions from here today. Try tomorrow.' }, 429);
  db.prepare(`INSERT INTO predictions (token_hash, contest, category, kind, picks, updated_at) VALUES (?, ?, ?, ?, ?, ?)
    ON CONFLICT(token_hash, contest, category, kind) DO UPDATE SET picks = excluded.picks, updated_at = excluded.updated_at`)
    .bind(tokenHash, body.contest, body.category, body.kind, JSON.stringify(body.picks), now).run();
  return reply({ ok: true });
}

function summary(url, db) {
  const contest = url.searchParams.get('contest');
  if (!config.contests[contest]) return reply({ error: 'Unknown competition.' }, 404);
  const rows = db.prepare('SELECT category, kind, picks FROM predictions WHERE contest = ?').bind(contest).all();
  return reply(summarise(rows), 200, 'public, max-age=60');
}

async function mine(request, db) {
  const token = request.headers.get('x-player-token') || '';
  if (!TOKEN.test(token)) return reply({ picks: [] });
  const rows = db.prepare('SELECT contest, category, kind, picks FROM predictions WHERE token_hash = ?').bind(await sha256(token)).all();
  return reply({ picks: rows.map(row => ({ ...row, picks: JSON.parse(row.picks) })) });
}

export async function handle(request, db) {
  const url = new URL(request.url);
  const route = `${request.method} ${url.pathname}`;
  if (route === 'POST /api/predictions') return save(request, db);
  if (route === 'GET /api/predictions/summary') return summary(url, db);
  if (route === 'GET /api/predictions/mine') return mine(request, db);
  return reply({ error: 'Not found.' }, 404);
}
