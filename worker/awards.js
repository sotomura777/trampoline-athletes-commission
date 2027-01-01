// The vote of the All-Europe Teams. Anonymous: no name, no email, no account (the owner's choice, 1 January 2027).
// The key of the device is stored only as a SHA-256 hash. Partial results are never told: the teams come after the vote closes.
import nominees from '../site/data/all_europe.json' with { type: 'json' };
import { fromAnotherSite, placeOfToday, readBody, reply, sha256 } from './http.js';
import { LIMITS, TOKEN, checkVote, eventsOf, stateOf, teamsOf } from './awards_rules.js';

export const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS votes (token_hash TEXT NOT NULL, season INTEGER NOT NULL, event TEXT NOT NULL,
     picks TEXT NOT NULL, updated_at TEXT NOT NULL, PRIMARY KEY (token_hash, season, event))`,
  `CREATE TABLE IF NOT EXISTS vote_counts (season INTEGER NOT NULL, event TEXT NOT NULL, nominee TEXT NOT NULL,
     votes INTEGER NOT NULL, PRIMARY KEY (season, event, nominee))`,
  `CREATE TABLE IF NOT EXISTS vote_rate (place_day TEXT PRIMARY KEY, day TEXT NOT NULL, writes INTEGER NOT NULL,
     new_devices INTEGER NOT NULL)`,
];

function withinLimits(db, place, day, isNewDevice) {
  db.prepare('DELETE FROM vote_rate WHERE day < ?').bind(day).run();
  const row = db.prepare('SELECT writes, new_devices FROM vote_rate WHERE place_day = ?').bind(place).first();
  const writes = (row?.writes || 0) + 1;
  const newDevices = (row?.new_devices || 0) + (isNewDevice ? 1 : 0);
  if (writes > LIMITS.writesPerDay || newDevices > LIMITS.newDevicesPerDay) return false;
  db.prepare(`INSERT INTO vote_rate (place_day, day, writes, new_devices) VALUES (?, ?, ?, ?)
    ON CONFLICT(place_day) DO UPDATE SET writes = excluded.writes, new_devices = excluded.new_devices`)
    .bind(place, day, writes, newDevices).run();
  return true;
}

function count(db, season, event, picks, change) {
  picks.forEach(nominee => db.prepare(`INSERT INTO vote_counts (season, event, nominee, votes) VALUES (?, ?, ?, MAX(?, 0))
    ON CONFLICT(season, event, nominee) DO UPDATE SET votes = MAX(votes + ?, 0)`).bind(season, event, nominee, change, change).run());
}

// A device that votes again in the same event changes its vote: the old one stops counting.
async function save(request, db, config, now) {
  if (fromAnotherSite(request)) return reply({ error: 'Not allowed.' }, 403);
  const body = await readBody(request, LIMITS.bodyBytes);
  const error = checkVote(config, body, now);
  if (error) return reply({ error }, 400);
  const { season } = config;
  const { event, picks } = body;
  const moment = new Date(now).toISOString();
  const day = moment.slice(0, 10);
  const tokenHash = await sha256(body.token);
  const place = await placeOfToday(request, day);
  const known = db.prepare('SELECT 1 FROM votes WHERE token_hash = ? LIMIT 1').bind(tokenHash).first();
  if (!withinLimits(db, place, day, !known)) return reply({ error: 'Too many votes from here today. Try tomorrow.' }, 429);
  const old = db.prepare('SELECT picks FROM votes WHERE token_hash = ? AND season = ? AND event = ?')
    .bind(tokenHash, season, event).first();
  if (old) count(db, season, event, JSON.parse(old.picks), -1);
  count(db, season, event, picks, 1);
  db.prepare(`INSERT INTO votes (token_hash, season, event, picks, updated_at) VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(token_hash, season, event) DO UPDATE SET picks = excluded.picks, updated_at = excluded.updated_at`)
    .bind(tokenHash, season, event, JSON.stringify(picks), moment).run();
  return reply({ ok: true });
}

async function mine(request, db, config) {
  const token = request.headers.get('x-voter-token') || '';
  if (!TOKEN.test(token)) return reply({ votes: {} });
  const rows = db.prepare('SELECT event, picks FROM votes WHERE token_hash = ? AND season = ?')
    .bind(await sha256(token), config.season).all();
  return reply({ votes: Object.fromEntries(rows.map(row => [row.event, JSON.parse(row.picks)])) });
}

function teams(db, config, now) {
  if (stateOf(config.voting, now) !== 'closed') return reply({ error: 'The teams are known when the vote closes.' }, 403);
  const votes = {};
  db.prepare('SELECT event, nominee, votes FROM vote_counts WHERE season = ?').bind(config.season).all()
    .forEach(row => { (votes[row.event] ??= {})[row.nominee] = row.votes; });
  const events = [...eventsOf(config).keys()].map(event => [event, teamsOf(config, event, votes[event] || {})]);
  return reply({ season: config.season, events: Object.fromEntries(events) }, 200, 'public, max-age=60');
}

// config and now are only given by the tests
export async function handle(request, db, env, config = nominees, now = Date.now()) {
  const route = `${request.method} ${new URL(request.url).pathname}`;
  if (route === 'POST /api/awards') return save(request, db, config, now);
  if (route === 'GET /api/awards/mine') return mine(request, db, config);
  if (route === 'GET /api/awards/teams') return teams(db, config, now);
  return reply({ error: 'Not found.' }, 404);
}
