// What can go on a card. No drawing and no page here, so it can be tested alone.
export const OWN_RESULT = 'own';
const SERIES = 'series_points';

export const fullName = (card) => [card.first, card.last].filter(Boolean).join(' ');

// The two numbers of the select screen: a record first, then the best score and the time of flight, then results.
export function headlineStats(card, metrics) {
  const own = card.moments.filter((moment) => moment.discipline === card.discipline);
  const rank = (moment) => {
    if (moment.kind === 'world_record') return 0;
    const place = ['score', 'time_of_flight', 'difficulty', 'execution'].indexOf(moment.metric);
    if (place >= 0) return 1 + place;
    return moment.kind === 'medal' ? 5 : 6;
  };
  return own
    .map((moment, index) => ({ moment, order: rank(moment) * 100 + index }))
    .sort((one, other) => one.order - other.order)
    .slice(0, 2)
    .map(({ moment }) => ({
      value: moment.value,
      caption: moment.metric ? statCaption(moment, metrics) : `${moment.label}, ${moment.event.split(',')[0]}`,
    }));
}

function statCaption(moment, metrics) {
  if (moment.kind === 'world_record') return `${metrics[moment.discipline][moment.metric].name}, world record`;
  if (moment.metric === 'time_of_flight') return 'seconds in the air';
  const year = moment.event.match(/\b(19|20)\d\d\b/);
  return [metrics[moment.discipline][moment.metric].name, year?.[0]].filter(Boolean).join(', ');
}

// Two athletes are compared only in the same discipline and the same period of the rules, which each measure has its own.
export function sharedMeasures(card, rival, data) {
  const measures = [];
  const { discipline } = card;
  const [ownBests, rivalBests] = [card, rival].map(({ bests }) => bests?.[discipline]);
  if (card.discipline === rival.discipline && card[SERIES] && rival[SERIES]) {
    measures.push({
      id: SERIES,
      name: `World Cup points ${data.season}`,
      caption: `World Cup points, ${data.season}`,
      values: [String(card[SERIES]), String(rival[SERIES])],
    });
  }
  for (const [metric, meta] of Object.entries(data.metrics[discipline])) {
    const [one, other] = [ownBests?.[metric], rivalBests?.[metric]];
    const era = ownBests?.era[metric];
    const isSmall = [ownBests, rivalBests].some((bests) => bests?.small?.includes(metric));
    if (one && other && era === rivalBests.era[metric]) {
      measures.push({
        id: metric,
        name: meta.name,
        caption: `${meta.name}, rules ${era}${isSmall ? ', smaller competition included' : ''}`,
        values: [one, other],
      });
    }
  }
  return measures;
}

export function rivalsOf(id, data) {
  const card = data.athletes[id];
  return listed(id, data, (other) => other.gender === card.gender && sharedMeasures(card, other, data).length);
}

// Anyone from trampoline can be the partner: pairs change from one competition to the next, and there is mixed synchro.
export const partnersOf = (id, data) => listed(id, data, (other) => other.discipline === 'TRA' || other.also_trampoline);

function listed(id, data, accepts) {
  const used = new Map();
  return Object.entries(data.athletes)
    .filter(([otherId, other]) => otherId !== String(id) && accepts(other))
    .map(([otherId, other]) => {
      const name = `${fullName(other)} (${other.country})`;
      const repeated = used.has(name);
      used.set(name, true);
      return { id: otherId, card: other, label: repeated ? `${name} ${otherId}` : name };
    })
    .sort((one, other) => one.label.localeCompare(other.label));
}

// The partner of a result we hold comes with a name and a country; the drawing also needs to know woman or man.
export function withPartnerGender(moment, card, data) {
  const known = data.athletes[moment.partner.id]?.gender || moment.partner.gender;
  const other = card.gender === 'male' ? 'female' : 'male';
  const gender = known || (moment.caption.startsWith('mixed') ? other : card.gender);
  return { ...moment, partner: { ...moment.partner, gender } };
}

// The rival suggested first: the closest one on the first measure they share.
export function closestRival(id, rivals, data) {
  const card = data.athletes[id];
  const distance = (rival) => {
    const [measure] = sharedMeasures(card, rival.card, data);
    const gap = Math.abs(Number(measure.values[0]) - Number(measure.values[1]));
    return measure.id === SERIES ? gap / 1000 : 1 + gap;
  };
  return rivals.reduce((best, rival) => (!best || distance(rival) < distance(best) ? rival : best), null);
}

export function ordinal(place) {
  if (place % 100 >= 10 && place % 100 <= 20) return `${place}th`;
  return `${place}${{ 1: 'st', 2: 'nd', 3: 'rd' }[place % 10] || 'th'}`;
}

// A result the site does not have yet. It never claims a national or a world record. Returns null while incomplete.
export function ownResult({ measure, value, event }, card, data) {
  const typed = value.trim().replace(',', '.');
  const base = { kind: 'own', discipline: card.discipline, event: event.trim() };
  if (measure === 'final') {
    return { ...base, label: 'Into the final', value: `Top ${data.final_places}`, caption: 'in the final' };
  }
  if (measure === 'place') {
    if (!/^[1-9]\d?$/.test(typed)) return null;
    return { ...base, label: 'New result', value: ordinal(Number(typed)), caption: 'place at the competition' };
  }
  const meta = data.metrics[card.discipline][measure];
  if (!meta || !/^\d{1,2}(\.\d{1,3})?$/.test(typed) || Number(typed) === 0) return null;
  const best = card.bests?.[card.discipline]?.[measure];
  const isBest = best && Number(typed) > Number(best);
  const decimals = Math.max(meta.decimals, (typed.split('.')[1] || '').length);
  return {
    ...base,
    label: isBest ? 'New personal best' : 'New result',
    value: Number(typed).toFixed(decimals),
    caption: meta.caption,
  };
}

export const fileName = (card, kind) => `${fullName(card)} ${kind}`
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, '-')
  .concat('.png');
