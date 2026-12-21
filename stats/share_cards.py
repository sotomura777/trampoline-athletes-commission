"""Share cards: for each athlete, the moments worth posting (records, bests, results, medals).

Writes site/data/share_cards.json (everybody, to compare) and site/data/share_cards/<wg_id>.json (the moments of one athlete).
Their shape is in docs/data-contract.md, the decisions in database/rules/share_cards.json.
"""
from collections import Counter

from stats import common, share_card_bests as bests, share_card_results as results

FILE = 'share_cards.json'
FOLDER = 'share_cards'


def names(row):
    first = (row['firstname'] or '').strip()
    last = (row['lastname'] or '').strip()
    return first, last.title() if last.isupper() else last


def record_moments(wg_id, records, rules):
    moments = []
    for record in records:
        if int(record['wg_id']) != wg_id:
            continue
        decimals = rules['metrics'][record['discipline']][record['metric']]['decimals']
        moments.append({
            'id': f"record-{record['metric']}",
            'kind': 'world_record',
            'discipline': record['discipline'],
            'metric': record['metric'],
            'label': 'World record',
            'value': f"{float(record['value']):.{decimals}f}",
            'caption': record['caption'],
            'event': record['event'],
        })
    return moments


def series_points(db):
    """Points of the latest World Cup series, for the pairs of rivals at the top of an individual event."""
    season = db.execute('SELECT max(substr(season, 1, 4)) FROM world_cup_series_top3').fetchone()[0]
    return season, {
        (row['category'], row['gymnast']): row['points']
        for row in db.execute("SELECT * FROM world_cup_series_top3 WHERE substr(season, 1, 4) = ? "
                              "AND gymnast NOT LIKE '%/%'", (season,))
    }


def athlete_card(row, moments, own_bests, points):
    first, last = names(row)
    disciplines = Counter(moment['discipline'] for moment in moments)
    main = disciplines.most_common(1)[0][0]
    for moment in moments:
        if moment['kind'] == 'world_record':
            main = moment['discipline']
    card = {
        'first': first,
        'last': last,
        'country': row['country_code'],
        'country_name': row['country_name'],
        'gender': row['gender'],
        'discipline': main,
        'moments': moments,
        'bests': own_bests,
    }
    if points is not None:
        card['series_points'] = points
    return card


def collect(db):
    rules = common.rule_json('share_cards.json')
    europe = common.european_federations()
    performances = bests.performances(db, rules)
    top = bests.tops(performances)
    national = bests.national_tops(performances, db)
    own_results = results.by_athlete(db, rules)
    records = common.rule_rows('world_records.csv')
    for record in records:
        record['event'] = results.event_title(db, int(record['event_id']), rules)
    season, points = series_points(db)
    event_of = {'TRA': 'Individual', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}

    athletes = {}
    for row in db.execute('SELECT * FROM athletes ORDER BY wg_id'):
        wg_id = row['wg_id']
        if row['country_code'] not in europe:
            continue
        special = record_moments(wg_id, records, rules)
        taken = {(moment['discipline'], moment['metric']) for moment in special}
        moments = special + bests.moments(wg_id, top, national, rules, taken) + own_results.get(wg_id, [])
        if not moments:
            continue
        gender = 'Men' if row['gender'] == 'male' else 'Women'
        ranked = [points.get((f'{gender} {event_of[code]}', f"{row['lastname']} {row['firstname']}"))
                  for code in event_of]
        athletes[wg_id] = athlete_card(
            row, moments, bests.for_duel(wg_id, top, rules),
            next((value for value in ranked if value is not None), None))
    return {'season': int(season), 'metrics': rules['metrics'], 'athletes': athletes}


def build():
    data = collect(common.database())
    for old in (common.SITE_DATA / FOLDER).glob('*.json'):
        old.unlink()
    for wg_id, card in data['athletes'].items():
        common.write_site_data(f'{FOLDER}/{wg_id}.json', {'moments': card.pop('moments')})
    return common.write_site_data(FILE, data)
