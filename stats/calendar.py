"""The calendar: the competitions to come and every season since 1964, with dates and places. Writes site/data/calendar.json.

To come: the official calendar (database/data/wg_events/calendar.json). Past: the list of the competitions we hold
(database/sources/competitions.csv), and the ones that only the official results have.
"""
import csv
import json

from stats import common

QUALIFIER = ' (Qualifying OG LA28)'
CONFIRMED = 'approved'
DISCIPLINES = ('TRA', 'SYN', 'DMT', 'TUM')
GROUPS = (('Seniors', ('senior',)), ('Juniors', ('junior', 'under_21')), ('Age groups', ('age_group',)))
LEVEL_NAMES = {'senior': 'seniors', 'under_21': 'under 21', 'junior': 'juniors', 'age_group': 'age groups'}
ONLY_IN_RESULTS = """SELECT event_id, MIN(start) AS start, event, city, host, GROUP_CONCAT(DISTINCT level) AS levels,
    GROUP_CONCAT(DISTINCT category) AS categories, GROUP_CONCAT(wg_ids, '|') AS members FROM event_results GROUP BY event_id"""


def clean(text):
    return ' '.join(text.split())


def to_come():
    events = json.loads((common.ROOT / 'database/data/wg_events/calendar.json').read_text(encoding='utf-8'))['data']
    return [{
        'event_id': event['id'], 'start': event['startevent'], 'end': event['endevent'],
        'name': clean(event['title'].replace(QUALIFIER, '')),
        'city': event['city']['name'].title(), 'country': event['city']['country']['code'],
        'disciplines': [code for code in DISCIPLINES if any(one['code'] == code for one in event['disciplines'])],
        'olympic_qualifier': QUALIFIER.strip() in event['title'],
        'confirmed': event['status'] == CONFIRMED,
    } for event in events]


def catalogue():
    with (common.ROOT / 'database/sources/competitions.csv').open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def official_ids(row):
    """'wg18347' is the number of the competition at World Gymnastics; other sources have ids of their own."""
    return [int(row[key][2:]) for key in ('event_id', 'other_event_id') if row[key].startswith('wg')]


def counted_in_exercises(db):
    """Athletes of each World Championships before the result books, where `competitions.csv` counts only the first places."""
    names = {}
    for event_id, athlete in db.execute("SELECT DISTINCT event_id, athlete FROM exercises WHERE event_id LIKE 'world_championships_%'"):
        names.setdefault(event_id, set()).update(athlete.split(' / '))
    return {event_id: len(found) for event_id, found in names.items()}


def past(row, counted):
    numbers = official_ids(row)
    in_exercises = counted.get(f"world_championships_{row['year']}", 0) if row['event'] == 'World Championships' else 0
    return {
        'event_id': numbers[0] if numbers else None, 'start': row['first_day'], 'end': row['last_day'] or row['first_day'],
        'name': clean(row['event']), 'city': row['city'], 'country': row['country'] or None,
        'disciplines': row['disciplines'].split(), 'levels': row['levels'].split(),
        'athletes': max(int(row['athletes']), in_exercises), 'smaller': row['event_type'] in common.SMALL['event_types'],
    }


def discipline_of(category):
    if 'Synchro' in category:
        return 'SYN'
    return 'DMT' if 'Double-Mini' in category else 'TUM' if 'Tumbling' in category else 'TRA'


def only_in_results(row):
    found = {discipline_of(category) for category in row['categories'].split(',')}
    return {
        'event_id': row['event_id'], 'start': row['start'], 'end': row['start'], 'name': clean(row['event']),
        'city': row['city'].title(), 'country': row['host'], 'disciplines': [code for code in DISCIPLINES if code in found],
        'levels': row['levels'].split(','), 'athletes': len(set(row['members'].split('|')) - {''}), 'smaller': False,
    }


def group_of(competition):
    return next(name for name, levels in GROUPS if any(level in levels for level in competition['levels']))


def season(year, competitions):
    mine = sorted((one for one in competitions if one['start'][:4] == year), key=lambda one: (one['start'], one['name']))
    groups = []
    for name, _ in GROUPS:
        own = [{**one, 'levels': [LEVEL_NAMES[level] for level in one['levels']]} for one in mine if group_of(one) == name]
        if own:
            groups.append({'name': name, 'competitions': own})
    return {'year': int(year), 'groups': groups}


def every_competition(db):
    rows, counted = catalogue(), counted_in_exercises(db)
    known = {number for row in rows for number in [row['event_id'], *official_ids(row)]}
    return [past(row, counted) for row in rows] + [
        only_in_results(row) for row in db.execute(ONLY_IN_RESULTS) if row['event_id'] not in known]


def build():
    competitions = every_competition(common.database())
    years = sorted({one['start'][:4] for one in competitions}, reverse=True)
    content = {'coverage': 'The competitions whose results we hold, since 1964, and the official calendar of the coming seasons.',
               'estimated': False, 'to_come': to_come(), 'seasons': [season(year, competitions) for year in years]}
    return common.write_site_data('calendar.json', content)
