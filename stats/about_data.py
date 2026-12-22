"""How much data there is and how it was checked, for the page /data. Writes site/data/about_data.json."""
from stats import calendar, common

KINDS = common.rule_json('about_data.json')['kinds']
ROUTINES = 'SELECT event_type, COUNT(*) AS routines, MIN(year) AS first, MAX(year) AS last FROM exercises GROUP BY event_type'
ADDS_UP = '%add%up%'   # how the readers of the books write that the marks of a routine give its printed total
MEDALS = """SELECT COUNT(*) AS places, SUM(status IN ('official', 'two_sources')) AS confirmed
    FROM (SELECT status FROM history_places UNION ALL SELECT status FROM listed_places)"""


def one(db, query, *values):
    return db.execute(query, values).fetchone()[0]


def by_kind(db):
    """Routines and passes of each kind of competition, in the order of the rule file."""
    rows = {row['event_type']: row for row in db.execute(ROUTINES)}
    missing = set(rows) - {name for kind in KINDS for name in kind['event_types']}
    assert not missing, f'no place on the page for {missing}'
    lines = []
    for kind in KINDS:
        own = [rows[name] for name in kind['event_types'] if name in rows]
        lines.append({'name': kind['name'], 'routines': sum(row['routines'] for row in own),
                      'from': min(row['first'] for row in own), 'to': max(row['last'] for row in own)})
    return lines


def build():
    db = common.database()
    competitions = calendar.every_competition(db)
    years = [int(competition['start'][:4]) for competition in competitions]
    places = db.execute(MEDALS).fetchone()
    levels = [calendar.group_of(competition) for competition in competitions]
    routines = one(db, 'SELECT COUNT(*) FROM exercises')
    return common.write_site_data('about_data.json', {
        'athletes': one(db, 'SELECT COUNT(*) FROM athletes'),
        'athletes_with_results': one(db, 'SELECT COUNT(DISTINCT wg_id) FROM results'),
        'competitions': len(competitions),
        'competitions_by_level': {name: levels.count(name) for name, _ in calendar.GROUPS},
        'competitions_with_totals_only': sum(row['what_we_have'].startswith('totals') for row in calendar.catalogue()),
        'first_year': min(years),
        'last_year': max(years),
        'routines': routines,
        'routines_that_add_up': one(db, 'SELECT COUNT(*) FROM exercises WHERE "check" LIKE ?', ADDS_UP),
        'historic_places': places['places'], 'historic_places_confirmed': places['confirmed'],
        'routines_by_kind': by_kind(db),
    })
