// What goes on the post of a result. No drawing and no page here, so it can be tested alone.
export const eventKey = (discipline, gender) => `${discipline}-${gender}`;

// every athlete of one event, with the results of that person in it
export function peopleOf(posts, key) {
  return (posts.events[key] || []).map((entry) => {
    const card = posts.athletes[entry.wg_id];
    return { id: String(entry.wg_id), label: `${card.first} ${card.last} (${card.country})` };
  });
}

export const entryOf = (posts, key, id) => (posts.events[key] || []).find((entry) => String(entry.wg_id) === String(id));

// the place and the score, the one to show first in front. A pair has only the place.
export function measuresOf(entry) {
  const place = { id: 'place', name: 'My place' };
  if (!entry.score) return [place];
  const score = { id: 'score', name: 'My score' };
  return entry.first === 'score' ? [score, place] : [place, score];
}

export function momentOf(entry, measure) {
  const { discipline, label, value, caption, event, partner, kind } = entry;
  const eventName = caption.split(', ')[0];
  if (measure !== 'score') return { kind, discipline, label, value, caption: eventName, event, partner };
  return { kind, discipline, label, value: entry.score, caption: `${entry.score_caption}, ${eventName}`, event };
}

export const looksOf = (entry) => (entry.partner ? ['pair'] : ['flight', 'number']);
