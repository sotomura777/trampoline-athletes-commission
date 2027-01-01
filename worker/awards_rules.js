// Checks for one vote of the All-Europe Teams. Pure functions: no database, no network.
// The nominees and the days of the vote come from site/data/all_europe.json, written by stats/all_europe.py.

export const TOKEN = /^[0-9a-f]{32}$/;
// A training hall or a competition shares one address, so the limit of new devices is higher than in the predictions.
export const LIMITS = { bodyBytes: 2048, writesPerDay: 400, newDevicesPerDay: 20 };

// 'undecided' while the rules have no days, then 'before', 'open' and 'closed'
export function stateOf({ opens, closes }, now) {
  if (!opens || !closes) return 'undecided';
  if (now < Date.parse(opens)) return 'before';
  return now <= Date.parse(closes) ? 'open' : 'closed';
}

export function eventsOf(config) {
  return new Map(config.disciplines.flatMap(discipline => discipline.events).map(event => [event.id, event.nominees.map(one => one.id)]));
}

// Returns an error message for the person, or null when the vote can be saved.
export function checkVote(config, body, now) {
  if (!body || typeof body !== 'object') return 'Nothing was sent.';
  const { token, event, picks } = body;
  if (typeof token !== 'string' || !TOKEN.test(token)) return 'This device has no valid key. Reload the page.';
  const state = stateOf(config.voting, now);
  if (state !== 'open') return state === 'closed' ? 'The vote is closed.' : 'The vote is not open yet.';
  const nominees = eventsOf(config).get(event);
  if (!nominees) return 'Unknown event.';
  const places = config.athletes_per_team;
  if (!Array.isArray(picks) || picks.length !== places) return `Choose exactly ${places}.`;
  if (new Set(picks).size !== picks.length) return 'The same name was chosen twice.';
  if (!picks.every(pick => nominees.includes(pick))) return 'One of the names is not a nominee.';
  return null;
}

// The ids of each team, most voted first. With the same votes, the order of the nominees (the power ranking) decides.
export function teamsOf(config, event, votes) {
  const nominees = eventsOf(config).get(event);
  const order = nominees.filter(id => votes[id] > 0).sort((one, other) => votes[other] - votes[one]);
  const places = config.athletes_per_team;
  return config.teams.map((_, team) => order.slice(team * places, (team + 1) * places));
}
