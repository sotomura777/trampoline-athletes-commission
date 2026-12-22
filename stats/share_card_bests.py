"""Best numbers of each athlete under the latest rules in which they competed. Each number has its own periods of the rules."""
from collections import defaultdict

from database.record_periods import in_words, period_of
from stats.share_card_results import competition_title, city_title

DISCIPLINE_OF = {'Individual': 'TRA', 'Double-Mini': 'DMT', 'Tumbling': 'TUM'}
METRIC_COLUMNS = {
    'score': 'total',
    'difficulty': 'difficulty',
    'execution': 'execution',
    'time_of_flight': 'time_of_flight',
}


def european_events(db):
    rows = db.execute("SELECT DISTINCT year, city, start FROM event_results WHERE level = 'senior' "
                      "AND event LIKE '%European Championships%'")
    return {row['year']: (row['city'], row['start']) for row in rows}


def routine_rows(db):
    """Routines and passes with components: free ones only, completed ones only."""
    yield from db.execute("SELECT m.*, m.date AS start, "
                          '(SELECT city FROM event_results e WHERE e.event_id = m.event_id LIMIT 1) AS city '
                          'FROM major_routines m WHERE completed = 1 AND compulsory = 0 AND wg_id IS NOT NULL')
    yield from db.execute("SELECT *, 'European Championships' AS event, NULL AS city, NULL AS start FROM europeans_qualification_routines "
                          "WHERE discipline IN ('DMT', 'TUM') AND wg_id IS NOT NULL AND total > 0")


def performances(db, rules):
    """One entry per number: who, what, how much, where."""
    limits = rules['plausible_maximum']
    left_out = {(row['wg_id'], row['year'], row['metric']) for row in rules['left_out']}
    gender_of = {row['wg_id']: 'Men' if row['gender'] == 'male' else 'Women' for row in db.execute('SELECT * FROM athletes')}
    europeans = european_events(db)
    found = []

    def add(wg_id, discipline, metric, value, row, place):
        if value is None or value <= 0 or value > limits[discipline].get(metric, 0):
            return
        year = row['year']
        if (wg_id, year, metric) in left_out:
            return
        period = period_of(discipline, gender_of.get(wg_id), METRIC_COLUMNS[metric], year)
        if not period:
            return
        found.append({'wg_id': wg_id, 'discipline': discipline, 'metric': metric, 'value': round(value, 3),
                      'year': year, 'era': period, 'event': row['event'],
                      'city': place[0], 'date': place[1]})

    for row in routine_rows(db):
        place = row['city'], row['start']
        if not row['city'] and 'European Championships' in row['event']:
            place = europeans.get(row['year'], (None, None))
        for metric, column in METRIC_COLUMNS.items():
            if metric in rules['metrics'][row['discipline']] and column in row.keys():
                add(int(row['wg_id']), row['discipline'], metric, row[column], row, place)

    # since this year the score of a phase is the score of one routine, so World Cup qualifications count too
    for row in db.execute("SELECT * FROM event_results WHERE level = 'senior' AND year >= ? AND wg_ids NOT LIKE '%|%'",
                          (rules['single_routine_scores_from'],)):
        discipline = DISCIPLINE_OF.get(row['category'].partition(' ')[2])
        if not discipline:
            continue
        phases = ['score_semifinal', 'score_final'] + (['score_qualif'] if discipline == 'TRA' else [])
        for phase in phases:
            add(int(row['wg_ids']), discipline, 'score', row[phase], row, (row['city'], row['start']))
    return found


def tops(found):
    """{wg_id: {discipline: {metric: best}}} in the latest period of the rules of each metric."""
    latest = {}
    for item in found:
        key = item['wg_id'], item['discipline'], item['metric']
        latest[key] = max(latest.get(key, ''), item['era'])
    top = defaultdict(lambda: defaultdict(dict))
    for item in found:
        if item['era'] != latest[item['wg_id'], item['discipline'], item['metric']]:
            continue
        own = top[item['wg_id']][item['discipline']]
        if item['metric'] not in own or item['value'] > own[item['metric']]['value']:
            own[item['metric']] = item
    return top


def national_tops(found, db):
    """Highest value of each federation, by discipline, gender, era and metric."""
    who = {row['wg_id']: (row['country_code'], row['gender'][:1]) for row in db.execute('SELECT * FROM athletes')}
    best = {}
    for item in found:
        if item['wg_id'] not in who:
            continue
        key = (*who[item['wg_id']], item['discipline'], item['era'], item['metric'])
        best[key] = max(best.get(key, 0), item['value'])
    return {'who': who, 'best': best}


def show(value, decimals):
    """Two decimals as on the scoreboard, three where the old half points need them."""
    text = f'{value:.{decimals}f}'
    return text if abs(float(text) - value) < 1e-6 else f'{value:.{decimals + 1}f}'


def moments(wg_id, top, national, rules, taken):
    out = []
    for discipline, own in top.get(wg_id, {}).items():
        for metric, meta in rules['metrics'][discipline].items():
            if metric not in own or (discipline, metric) in taken:
                continue
            item = own[metric]
            key = (*national['who'].get(wg_id, (None, None)), discipline, item['era'], metric)
            is_national = national['best'].get(key) == item['value']
            out.append({
                'id': f'{discipline}-{metric}'.lower(),
                'kind': 'national_best' if is_national else 'personal_best',
                'discipline': discipline,
                'metric': metric,
                'label': 'National best' if is_national else 'Personal best',
                'value': show(item['value'], meta['decimals']),
                'caption': meta['caption'],
                'event': city_title(competition_title(item['event'], rules), item['year'], item['city']),
                'era': in_words(item['era']),
                'date': item['date'],
            })
    return sorted(out, key=lambda moment: moment['kind'] != 'national_best')


def for_duel(wg_id, top, rules):
    """The numbers two athletes can be compared on: same discipline, same period of the rules."""
    out = {}
    for discipline, own in top.get(wg_id, {}).items():
        out[discipline] = {
            metric: show(item['value'], rules['metrics'][discipline][metric]['decimals']) for metric, item in own.items()
        }
        out[discipline]['era'] = {metric: in_words(item['era']) for metric, item in own.items()}
    return out
