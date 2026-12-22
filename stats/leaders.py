"""The leaders of the season in each part of the score, by discipline, women and men apart, Europe and the whole world.

Every phase of the major senior competitions of the season, one line per athlete or pair with the best mark. Much easier trampoline
routines do not lead in execution, flight or displacement (database/rules/full_routine.json). Writes site/data/leaders.json.
"""
from collections import defaultdict

from stats import common
from stats.personal_bests import performances, short_name

RULES = common.rule_json('leaders.json')
SEASON = common.rule_json('power_ranking.json')['season']
CITIES = {row['printed']: row['name'] for row in common.rule_rows('city_names.csv')}
DISCIPLINES = tuple(RULES['marks'])
DECIMALS = {'total': 3, 'time_of_flight': 3, 'synchronisation': 2, 'horizontal_displacement': 2, 'execution': 2}
BAR = 88        # percent of the width that the bar of the leader fills
NEUTRAL = 'AIN'
PAIRS = """SELECT wg_id AS wg_ids, athlete, country, event, year, city, discipline, gender, score AS total, difficulty, execution,
        horizontal_displacement, synchronisation, 0 AS compulsory
    FROM exercises WHERE discipline = 'SYN' AND level = 'senior' AND year = ? AND score > 0
        AND "check" NOT LIKE 'interrupted%' AND "check" NOT LIKE 'not verified%' AND "check" NOT LIKE 'printed total differs%'
    ORDER BY date, rowid"""


def small_competitions(db):
    """(event, city) of the competitions that do not count here."""
    marks = ','.join('?' * len(RULES['left_out']))
    rows = db.execute(f'SELECT DISTINCT event, city FROM exercises WHERE event_type IN ({marks})', RULES['left_out'])
    return {tuple(row) for row in rows}


def in_season(db, rows):
    left_out = small_competitions(db)
    return [row for row in rows if row['year'] == SEASON and (row['event'], row['city']) not in left_out
            and not common.is_regional(row['event'])]


def individual(db):
    return [dict(row) | {'wg_ids': str(row['wg_id'])} for row in in_season(db, performances(db)) if not row['compulsory']]


def pairs(db):
    """The two of a pair in one order, whoever is printed first. The country of a neutral pair is the one of the profile."""
    today = {str(wg_id): country for wg_id, country in db.execute('SELECT wg_id, country_code FROM athletes')}
    found = []
    for row in in_season(db, db.execute(PAIRS, (SEASON,))):
        members = sorted(zip(row['wg_ids'].split('|'), row['athlete'].split(' / ')))
        country = today.get(members[-1][0], NEUTRAL) if row['country'] == NEUTRAL else row['country']
        found.append(dict(row) | {'wg_ids': '|'.join(one for one, _ in members), 'country': country, 'members': members})
    return found


def people_of(row, names, pages):
    members = row.get('members') or [(row['wg_ids'], '')]
    return [{'wg_id': int(wg_id) if wg_id and int(wg_id) in pages else None,
             'name': names[int(wg_id)] if wg_id and int(wg_id) in names else common.result_name(printed)}
            for wg_id, printed in members]


def best_of_each(rows, mark):
    """The best of each athlete or pair, the highest first. Between equal marks of one athlete, the first with a city."""
    best = {}
    for row in rows:
        if common.can_be_a_record(row, mark):
            own = best.get(row['wg_ids'])
            if not own or (row[mark], bool(row['city'])) > (own[mark], bool(own['city'])):
                best[row['wg_ids']] = row
    return sorted(best.values(), key=lambda row: -row[mark])


def board(rows, mark, names, pages):
    ranked = best_of_each(rows, mark)
    shown = ranked[:RULES['shown']]
    if not shown:
        return None
    values = [row[mark] for row in ranked]
    lines = [{'place': values.index(row[mark]) + 1, 'athletes': people_of(row, names, pages), 'country': row['country'],
              'value': round(row[mark], DECIMALS.get(mark, 1)), 'bar': round(row[mark] / values[0] * BAR, 1),
              'event': short_name(row['event'], row['year']),
              'city': CITIES.get(row['city'], (row['city'] or '').title())} for row in shown]
    tied = values.count(shown[-1][mark]) - [row[mark] for row in shown].count(shown[-1][mark])
    return {'mark': mark, 'lines': lines} | ({'tied': tied} if tied else {})


def collect(db):
    names = {row['wg_id']: common.display_name(row) for row in db.execute('SELECT * FROM athletes')}
    pages = common.athletes_with_page(db)
    groups = defaultdict(list)
    for row in individual(db) + pairs(db):
        groups[row['discipline'], row['gender']].append(row)
    europe = common.european_federations()
    lists = {'europe': {}, 'world': {}}
    for (discipline, gender), rows in sorted(groups.items(), key=lambda group: (DISCIPLINES.index(group[0][0]), group[0][1])):
        for scope, chosen in (('europe', [row for row in rows if row['country'] in europe]), ('world', rows)):
            boards = [board(chosen, mark, names, pages) for mark in RULES['marks'][discipline]]
            lists[scope].setdefault(discipline, {})[gender] = [one for one in boards if one]
    return lists


def build():
    db = common.database()
    content = {'season': SEASON, 'coverage': 'Seniors, every phase of the major competitions of the season.', 'estimated': False,
               **collect(db)}
    db.close()
    return common.write_site_data('leaders.json', content)
