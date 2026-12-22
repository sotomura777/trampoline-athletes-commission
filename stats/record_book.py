"""The record book: the best marks at each European Championships and at each World Championships, by discipline, women and men apart.

Europeans: the qualification, from the official result lists. World Championships: every phase, from the table `performances`, since 2009.
A mark is only shown for the years in which it has a place in database/rules/record_periods.csv. Writes site/data/record_book.json.
"""
from collections import defaultdict

from database.record_periods import compulsory_names, in_words, period_of
from stats import common

MARKS = ('total', 'difficulty', 'execution', 'time_of_flight', 'horizontal_displacement')
DECIMALS = {'total': 3, 'time_of_flight': 3}
HOLDERS_SHOWN = 2
FIRST_WORLD_YEAR = 2009
EUROPEANS = """SELECT wg_id, athlete_name, country_code AS country, year, discipline, gender, compulsory, 'qualification' AS phase,
        total, difficulty, execution, time_of_flight, horizontal_displacement
    FROM europeans_qualification_routines WHERE total IS NOT NULL ORDER BY athlete_name, country_code"""
WORLDS = """SELECT p.*, '' AS athlete_name FROM performances p WHERE event LIKE '%World Championships' AND year >= ?
    ORDER BY date, rowid"""


def holder(row, people):
    known = people.get(row['wg_id'])
    name = known['name'] if known else common.result_name(row['athlete_name'])
    return {'wg_id': row['wg_id'] if known and known['has_page'] else None, 'name': name, 'country': row['country'][:3]}


def best_mark(rows, mark, people):
    """The value and who has it, each athlete once."""
    measured = [row for row in rows if row[mark] is not None]
    if not measured:
        return None
    value = max(row[mark] for row in measured)
    holders = {}
    for row in measured:
        if row[mark] == value:
            holders.setdefault((row['wg_id'], row['athlete_name']), holder(row, people))
    best = {'value': round(value, DECIMALS.get(mark, 1)), 'holders': list(holders.values())[:HOLDERS_SHOWN]}
    return best | ({'more': len(holders) - HOLDERS_SHOWN} if len(holders) > HOLDERS_SHOWN else {})


def championships(rows, people, only_known_periods):
    """The latest first. The compulsory routine of trampoline has a line of its own, after the voluntary one."""
    groups = defaultdict(list)
    for row in rows:
        groups[row['discipline'], row['gender'].title(), row['year'], bool(row['compulsory'])].append(row)
    lines = []
    for (discipline, gender, year, compulsory), found in sorted(groups.items(), key=lambda group: (-group[0][2], group[0])):
        marks = {mark: best_mark(found, mark, people) for mark in MARKS
                 if not only_known_periods or period_of(discipline, gender, mark, year, compulsory)}
        rules = period_of(discipline, gender, 'total', year)
        if not rules or not any(marks.values()):
            continue
        line = {'discipline': discipline, 'gender': gender, 'year': year, 'rules': in_words(rules),
                'marks': {mark: best for mark, best in marks.items() if best}}
        if compulsory:
            line['compulsory'] = compulsory_names()[period_of(discipline, gender, 'total', year, True)]
        lines.append(line)
    return lines


def collect(db):
    pages = common.athletes_with_page(db)
    people = {row['wg_id']: {'name': common.display_name(row), 'has_page': row['wg_id'] in pages}
              for row in db.execute('SELECT * FROM athletes')}
    return {'europe': championships(db.execute(EUROPEANS), people, False),
            'world': championships(db.execute(WORLDS, (FIRST_WORLD_YEAR,)), people, True)}


def build():
    db = common.database()
    coverage = 'Seniors, individual events. Europeans: qualification since 2016, without 2021. World Championships: every phase since 2009.'
    content = {'coverage': coverage, 'estimated': False, **collect(db)}
    db.close()
    return common.write_site_data('record_book.json', content)
