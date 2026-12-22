"""Share cards: for each athlete, the moments worth posting (records, bests, results, medals).

Writes site/data/share_cards.json (everybody, to choose from), site/data/share_card_bests/<gender>.json (their numbers, to compare)
and site/data/share_cards/<wg_id>.json (the moments of one athlete).
Their shape is in docs/data-contract.md, the decisions in database/rules/share_cards.json.
"""
from collections import Counter
from datetime import date

from stats import common, share_card_bests as bests, share_card_results as results, share_card_story as story

FILE = 'share_cards.json'
FOLDER = 'share_cards'
BESTS_FOLDER = 'share_card_bests'
OWN_FILE = ('moments', 'pairs', 'season', 'highlight')
GENDERS = ('female', 'male')
ONLY_HERE = ('place', 'individual', 'importance', 'date', 'final', 'scores')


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
            'date': record['date'],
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


def shown(moments):
    return [{key: value for key, value in moment.items() if key not in ONLY_HERE} for moment in moments]


def last_day(db):
    row = db.execute("SELECT max(start) FROM event_results WHERE level = 'senior' "
                     "AND category IN ('Men Individual', 'Women Individual')").fetchone()
    return date.fromisoformat(row[0])


def athlete_card(row, moments, own_bests, points, everything, rules, latest_day):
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
        'moments': shown(moments),
        'bests': own_bests,
        'pairs': shown(results.choose_pairs(everything, rules)),
        'season': story.season(everything, main, rules['metrics'][main]['score']['decimals']),
        'highlight': story.highlight(moments, latest_day, rules),
    }
    if main != 'TRA' and 'TRA' in own_bests:
        card['also_trampoline'] = True
    if points is not None:
        card['series_points'] = points
    return card


def collect(db):
    rules = common.rule_json('share_cards.json') | {'medal_order': common.rule_json('medal_order.json')}
    europe = common.european_federations()
    performances = bests.performances(db, rules)
    top = bests.tops(performances)
    national = bests.national_tops(performances)
    own_results = results.by_athlete(db, rules)
    records = common.rule_rows('world_records.csv')
    for record in records:
        record['event'] = results.event_title(db, int(record['event_id']), rules)
        record['date'] = db.execute('SELECT start FROM event_results WHERE event_id = ?', (record['event_id'],)).fetchone()[0]
    profile_finals = story.profile_finals(db)
    latest_day = last_day(db)
    season, points = series_points(db)
    event_of = {'TRA': 'Individual', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}

    athletes = {}
    for row in db.execute('SELECT * FROM athletes ORDER BY wg_id'):
        wg_id = row['wg_id']
        if row['country_code'] not in europe:
            continue
        special = record_moments(wg_id, records, rules)
        taken = {(moment['discipline'], moment['metric']) for moment in special}
        everything = own_results.get(wg_id, [])
        moments = (special + story.first_times(everything, profile_finals.get(wg_id, {}), rules)
                   + bests.moments(wg_id, top, national, rules, taken) + results.choose(everything, rules))
        if not moments:
            continue
        gender = 'Men' if row['gender'] == 'male' else 'Women'
        ranked = [points.get((f'{gender} {event_of[code]}', f"{row['lastname']} {row['firstname']}"))
                  for code in event_of]
        athletes[wg_id] = athlete_card(
            row, moments, bests.for_duel(wg_id, top, rules),
            next((value for value in ranked if value is not None), None), everything, rules, latest_day)
    return {'season': int(season), 'final_places': rules['final_places'], 'metrics': rules['metrics'], 'athletes': athletes}


def build():
    data = collect(common.database())
    for old in (common.SITE_DATA / FOLDER).glob('*.json'):
        old.unlink()
    for wg_id, card in data['athletes'].items():
        common.write_site_data(f'{FOLDER}/{wg_id}.json', {key: card.pop(key) for key in OWN_FILE})
    for gender in GENDERS:
        own = {wg_id: card.pop('bests') for wg_id, card in data['athletes'].items() if card['gender'] == gender}
        common.write_site_data(f'{BESTS_FOLDER}/{gender}.json', {wg_id: bests for wg_id, bests in own.items() if bests})
    return common.write_site_data(FILE, data)
