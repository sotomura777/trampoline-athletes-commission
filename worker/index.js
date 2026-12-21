// Server of the site. Pages and files are served as static assets; only /api/* reaches this code.
// Predictions are stored in Cloudflare D1 (binding DB), never in the repository.
// Only a nickname is kept for each person: no email, no account. The device key is stored as a SHA-256 hash,
// and the IP address only as a hash of the IP and the day, to limit how many predictions one place can send.
import config from './contests.json';
import { LIMITS, checkPrediction, nicknameKey, summarise } from './rules.js';

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS players (token_hash TEXT PRIMARY KEY, nickname TEXT NOT NULL,
     nick_key TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS predictions (token_hash TEXT NOT NULL, contest TEXT NOT NULL, category TEXT NOT NULL,
     kind TEXT NOT NULL, picks TEXT NOT NULL, updated_at TEXT NOT NULL, PRIMARY KEY (token_hash, contest, category, kind))`,
  `CREATE TABLE IF NOT EXISTS rate (place_day TEXT PRIMARY KEY, day TEXT NOT NULL, writes INTEGER NOT NULL,
     new_players INTEGER NOT NULL)`,
];
let ready = false;

async function ensureSchema(db) {
  if (ready) return;
  await db.batch(SCHEMA.map(sql => db.prepare(sql)));
  ready = true;
}

async function sha256(text) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, '0')).join('');
}

function reply(data, status = 200, cache = 'no-store') {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache, 'x-content-type-options': 'nosniff' },
  });
}

async function readBody(request) {
  const text = await request.text();
  if (text.length > LIMITS.bodyBytes) return null;
  try { return JSON.parse(text); } catch { return null; }
}

async function countPlace(db, request, isNewPlayer) {
  const day = new Date().toISOString().slice(0, 10);
  const place = await sha256((request.headers.get('cf-connecting-ip') || 'unknown') + '|' + day);
  await db.prepare('DELETE FROM rate WHERE day < ?').bind(day).run();
  const row = await db.prepare('SELECT writes, new_players FROM rate WHERE place_day = ?').bind(place).first();
  const writes = (row?.writes || 0) + 1;
  const newPlayers = (row?.new_players || 0) + (isNewPlayer ? 1 : 0);
  if (writes > LIMITS.writesPerDay || newPlayers > LIMITS.newPlayersPerDay) return false;
  await db.prepare(`INSERT INTO rate (place_day, day, writes, new_players) VALUES (?, ?, ?, ?)
    ON CONFLICT(place_day) DO UPDATE SET writes = excluded.writes, new_players = excluded.new_players`)
    .bind(place, day, writes, newPlayers).run();
  return true;
}

async function savePrediction(request, env) {
  const origin = request.headers.get('origin');
  if (origin && origin !== new URL(request.url).origin) return reply({ error: 'Not allowed.' }, 403);
  const body = await readBody(request);
  const error = checkPrediction(config, body, Date.now());
  if (error) return reply({ error }, 400);
  const db = env.DB;
  const tokenHash = await sha256(body.token);
  const nickname = body.nickname.trim();
  const key = nicknameKey(nickname);
  const player = await db.prepare('SELECT nick_key FROM players WHERE token_hash = ?').bind(tokenHash).first();
  if (!(await countPlace(db, request, !player))) return reply({ error: 'Too many predictions from here today. Try tomorrow.' }, 429);
  if (!player || player.nick_key !== key) {
    const taken = await db.prepare('SELECT token_hash FROM players WHERE nick_key = ?').bind(key).first();
    if (taken && taken.token_hash !== tokenHash) return reply({ error: 'This nickname is taken. Choose another one.' }, 409);
  }
  const now = new Date().toISOString();
  await db.batch([
    db.prepare(`INSERT INTO players (token_hash, nickname, nick_key, created_at) VALUES (?, ?, ?, ?)
      ON CONFLICT(token_hash) DO UPDATE SET nickname = excluded.nickname, nick_key = excluded.nick_key`)
      .bind(tokenHash, nickname, key, now),
    db.prepare(`INSERT INTO predictions (token_hash, contest, category, kind, picks, updated_at) VALUES (?, ?, ?, ?, ?, ?)
      ON CONFLICT(token_hash, contest, category, kind) DO UPDATE SET picks = excluded.picks, updated_at = excluded.updated_at`)
      .bind(tokenHash, body.contest, body.category, body.kind, JSON.stringify(body.picks), now),
  ]);
  return reply({ ok: true });
}

async function summary(url, env) {
  const contest = url.searchParams.get('contest');
  if (!config.contests[contest]) return reply({ error: 'Unknown competition.' }, 404);
  const { results } = await env.DB.prepare('SELECT category, kind, picks FROM predictions WHERE contest = ?').bind(contest).all();
  return reply(summarise(results), 200, 'public, max-age=60');
}

async function mine(request, env) {
  const token = request.headers.get('x-player-token') || '';
  if (!/^[0-9a-f]{32}$/.test(token)) return reply({ picks: [] });
  const tokenHash = await sha256(token);
  const player = await env.DB.prepare('SELECT nickname FROM players WHERE token_hash = ?').bind(tokenHash).first();
  const { results } = await env.DB.prepare('SELECT contest, category, kind, picks FROM predictions WHERE token_hash = ?')
    .bind(tokenHash).all();
  return reply({ nickname: player?.nickname || null, picks: results.map(r => ({ ...r, picks: JSON.parse(r.picks) })) });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith('/api/')) return env.ASSETS.fetch(request);
    if (!env.DB) return reply({ error: 'Saving is not switched on yet.' }, 503);
    try {
      await ensureSchema(env.DB);
      if (url.pathname === '/api/predictions' && request.method === 'POST') return await savePrediction(request, env);
      if (url.pathname === '/api/predictions/summary' && request.method === 'GET') return await summary(url, env);
      if (url.pathname === '/api/predictions/mine' && request.method === 'GET') return await mine(request, env);
      return reply({ error: 'Not found.' }, 404);
    } catch (e) {
      console.error(e);
      return reply({ error: 'Something went wrong. Try again in a minute.' }, 500);
    }
  },
};
