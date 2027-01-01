// The votes of this device: what is being chosen, what the server already has, and how to send it.
const API = '/api/awards';
const KEY = 'tac_vote_token';
const DRAFT = 'tac_vote_draft';

function newToken() {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  return [...bytes].map((byte) => byte.toString(16).padStart(2, '0')).join('');
}

// Without storage (a private window, for some browsers) the vote still works until the page is closed.
function remembered(key, otherwise) {
  try {
    const value = localStorage.getItem(key) ?? otherwise;
    localStorage.setItem(key, value);
    return value;
  } catch {
    return otherwise;
  }
}

const token = remembered(KEY, newToken());

export function createVotes(season) {
  const draftKey = `${DRAFT}_${season}`;
  const chosen = JSON.parse(remembered(draftKey, '{}'));
  const sent = {};

  const keep = () => {
    try { localStorage.setItem(draftKey, JSON.stringify(chosen)); } catch { /* only kept while the page is open */ }
  };
  const picksOf = (event) => chosen[event] ?? [];
  const same = (one, other) => one.length === other.length && one.every((id) => other.includes(id));

  return {
    picksOf,
    isSent: (event) => Boolean(sent[event]) && same(sent[event], picksOf(event)),
    wasSent: (event) => Boolean(sent[event]),
    toggle(event, id) {
      const picks = picksOf(event);
      chosen[event] = picks.includes(id) ? picks.filter((other) => other !== id) : [...picks, id];
      keep();
    },
    // what this device voted before wins over an unfinished draft of the same event only when there is no draft
    async load() {
      const answer = await fetch(`${API}/mine`, { headers: { 'x-voter-token': token } });
      if (!answer.ok) return;
      const { votes } = await answer.json();
      Object.entries(votes).forEach(([event, picks]) => {
        sent[event] = picks;
        if (!picksOf(event).length) chosen[event] = [...picks];
      });
      keep();
    },
    async send(event) {
      const picks = [...picksOf(event)];
      const answer = await fetch(API, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ token, event, picks }),
      });
      const { error } = await answer.json();
      if (!answer.ok) throw new Error(error);
      sent[event] = picks;
    },
  };
}

export async function fetchTeams() {
  const answer = await fetch(`${API}/teams`);
  if (!answer.ok) throw new Error('The teams are not ready.');
  return (await answer.json()).events;
}
