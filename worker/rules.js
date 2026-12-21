// Checks for one prediction sent by the Predictions page. Pure functions: no database, no network.
// The list of competitions, categories and candidates comes from contests.json, written by the site generator.

export const NICKNAME = /^[\p{L}\p{N} _.-]{3,20}$/u;
export const TOKEN = /^[0-9a-f]{32}$/;
export const LIMITS = { bodyBytes: 4096, writesPerDay: 80, newPlayersPerDay: 5 };

export function nicknameKey(nickname) {
  return nickname.normalize('NFKC').trim().toLowerCase().replace(/\s+/g, ' ');
}

// Returns an error message for the person, or null when the prediction can be saved.
export function checkPrediction(config, body, now) {
  if (!body || typeof body !== 'object') return 'Nothing was sent.';
  const { token, nickname, contest, category, kind, picks } = body;
  if (typeof token !== 'string' || !TOKEN.test(token)) return 'This device has no valid key. Reload the page.';
  if (typeof nickname !== 'string' || !NICKNAME.test(nickname.trim())) {
    return 'Choose a nickname of 3 to 20 letters or numbers.';
  }
  const c = config.contests[contest];
  if (!c) return 'Unknown competition.';
  if (now >= Date.parse(c.lock)) return 'This competition has started: picks are locked.';
  if (!c.cats.includes(category)) return 'This category is not part of this competition.';
  if (!c.kinds.includes(kind)) return 'Unknown kind of prediction.';
  const need = config.picks[kind];
  if (!Array.isArray(picks) || picks.length !== need) return `Pick exactly ${need}.`;
  if (new Set(picks).size !== picks.length) return 'The same athlete was picked twice.';
  const allowed = new Set((c.europe ? config.candsEU : config.cands)[category] || []);
  if (!picks.every(p => typeof p === 'string' && allowed.has(p))) return 'One of the athletes is not on the list.';
  return null;
}

// Adds up the saved predictions of one competition: how many people picked each athlete.
export function summarise(rows) {
  const counts = {};
  const players = {};
  for (const row of rows) {
    const picks = JSON.parse(row.picks);
    const byKind = (counts[row.category] ??= {});
    const byId = (byKind[row.kind] ??= {});
    for (const id of picks) byId[id] = (byId[id] || 0) + 1;
    const k = row.category + '|' + row.kind;
    players[k] = (players[k] || 0) + 1;
  }
  return { counts, players };
}
