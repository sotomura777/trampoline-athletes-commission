"""The record book: the best marks of each year in the major competitions of the whole world, by discipline, women and men apart.

One list with every major competition and one for each kind (database/rules/major_competitions.json, which also has the first year).

Every phase, team finals included, from the table `performances`: the first year of a kind is the first with all its phases. The
execution, flight and displacement of routines much easier than a full one are not records (database/rules/full_routine.json).
A mark is only shown for the years in which it has a place in database/rules/record_periods.csv. Writes site/data/record_book.json.
"""
from collections import defaultdict

from database.record_periods import compulsory_names, in_words, period_of
from stats import common
from stats.personal_bests import short_name

MARKS = ('total', 'difficulty', 'execution', 'time_of_flight', 'horizontal_displacement')
DECIMALS = {'total': 3, 'time_of_flight': 3}
HOLDERS_SHOWN = 2
FIRST_YEAR = {kind['id']: kind['record_book_from'] for kind in (common.MAJOR['all'], *common.MAJOR['kinds'])}
COVERAGE = ('Seniors, individual events and team finals, every phase. Olympic Games since 2012, World Championships since 2009, '
            'European Championships since 2012, World Cups since 2021.')
WITH_PLACE = (common.ALL_MAJOR, 'world_cups')    # lists with several competitions in one year: each mark says where
ONE_OF = {kind['id']: kind['one'] for kind in common.MAJOR['kinds']}
CITIES = {row['printed']: row['name'] for row in common.rule_rows('city_names.csv')}


def holder(row, people):
    known = people[row['wg_id']]
    name = known['name']
    return {'wg_id': row['wg_id'] if known['has_page'] else None, 'name': name, 'country': row['country'][:3]}


def place_of(row):
    """'World Cup, Coimbra'. Some older lists do not have the city, and some names already have it."""
    event = ONE_OF.get(common.major_kind(row['event'])) or short_name(row['event'], row['year'])
    city = CITIES.get(row['city'], (row['city'] or '').title())
    return event if city.split(' ')[0] in event else f'{event}, {city}'


def best_mark(rows, mark, people, with_place):
    """The value and who has it, each athlete once."""
    measured = [row for row in rows if common.can_be_a_record(row, mark)]
    if not measured:
        return None
    value = max(row[mark] for row in measured)
    holders = {}
    for row in measured:
        if row[mark] == value:
            holders.setdefault(row['wg_id'], holder(row, people)
                               | ({'place': place_of(row)} if with_place else {}) | ({'one_source': True} if row['one_source'] else {}))
    best = {'value': round(value, DECIMALS.get(mark, 1)), 'holders': list(holders.values())[:HOLDERS_SHOWN]}
    return best | ({'more': len(holders) - HOLDERS_SHOWN} if len(holders) > HOLDERS_SHOWN else {})


def years_of(rows, people, with_place):
    """The latest first. The compulsory routine of trampoline has a line of its own, after the voluntary one."""
    groups = defaultdict(list)
    for row in rows:
        groups[row['discipline'], row['gender'].title(), row['year'], bool(row['compulsory'])].append(row)
    lines = []
    for (discipline, gender, year, compulsory), found in sorted(groups.items(), key=lambda group: (-group[0][2], group[0])):
        marks = {mark: best_mark(found, mark, people, with_place) for mark in MARKS
                 if period_of(discipline, gender, mark, year, compulsory)}
        rules = period_of(discipline, gender, 'total', year)
        if not rules or not any(marks.values()):
            continue
        line = {'discipline': discipline, 'gender': gender, 'year': year, 'rules': in_words(rules),
                'marks': {mark: best for mark, best in marks.items() if best}}
        if compulsory:
            line['compulsory'] = compulsory_names()[period_of(discipline, gender, 'total', year, True)]
        lines.append(line)
    return lines


def counts(row, small):
    """The major competitions, each kind from the first year with all its phases."""
    if (row['event'], row['city']) in small or common.is_regional(row['event']):
        return False
    if any(word in row['event'] for word in common.MAJOR['never']):
        return False
    return row['year'] >= FIRST_YEAR[common.major_kind(row['event']) or common.ALL_MAJOR]


def collect(db):
    small = common.small_competitions(db)
    pages = common.athletes_with_page(db)
    people = {row['wg_id']: {'name': common.display_name(row), 'has_page': row['wg_id'] in pages}
              for row in db.execute('SELECT * FROM athletes')}
    rows = [dict(row) for row in db.execute('SELECT * FROM performances ORDER BY date, one_source, rowid') if counts(row, small)]
    return {kind: years_of([row for row in own if row['year'] >= FIRST_YEAR[kind]], people, kind in WITH_PLACE)
            for kind, own in common.by_kind(rows).items()}


def build():
    db = common.database()
    content = {'coverage': COVERAGE, 'estimated': False, 'competitions': collect(db)}
    db.close()
    return common.write_site_data('record_book.json', content)
