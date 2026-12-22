"""Personal bests of each athlete and national records of each federation, in each period of the rules.

Writes site/data/bests/<wg_id>.json and site/data/national_records/<country>.json. Each mark is divided only by the changes of the code that
affect it, and the compulsory routine of trampoline has bests of its own (decided by the owner on 22 December 2026).
National records of execution, flight and displacement leave out much easier routines (`full_routine.json`), personal bests do not.
Competitions that are not major count here, marked as `small` (`small_competitions.json`), and so do team finals.
`one_source` marks the ones that no official sheet confirms.
"""
import re
from collections import defaultdict

from database.record_periods import compulsory_names, period_of
from stats import common

FOLDER = 'bests'
COUNTRY_FOLDER = 'national_records'
MARKS = ('total', 'execution', 'difficulty', 'time_of_flight', 'horizontal_displacement')
DISCIPLINES = ('TRA', 'DMT', 'TUM')
WORDS_LEFT_OUT = re.compile(r'^\d+(st|nd|rd|th) (?=.*Championships)|FIG |Trampoline Gymnastics |Trampoline & Tumbling |Senior ')
COMPULSORY = compulsory_names()       # what the compulsory routine asked for in each period
ONE_LIST = 'all exercises'            # the competition had no phases


def short_name(event, year):
    """The year is shown next to the name, so it is not repeated in it."""
    name = WORDS_LEFT_OUT.sub('', event).replace(str(year), '', 1)
    return ' '.join(name.split()).strip(' -')


def performances(db):
    """The oldest first, so the first time that a mark was reached is the one that is kept. Of two copies of a mark, the official one."""
    small = common.small_competitions(db)
    return [dict(row) | {'small': (row['event'], row['city']) in small}
            for row in db.execute('SELECT * FROM performances ORDER BY date, one_source, rowid')]


def reached(row, mark):
    return row[mark] is not None


def best_marks(rows, owner, counts=reached):
    """{(owner, discipline, gender, mark, compulsory, period): row with the highest value}. owner: the column of whom the best is.
    counts(row, mark): whether that mark of that routine can be the best."""
    best = {}
    for row in rows:
        for mark in MARKS:
            if not counts(row, mark):
                continue
            period = period_of(row['discipline'], row['gender'], mark, row['year'], bool(row['compulsory']))
            key = row[owner], row['discipline'], row['gender'], mark, row['compulsory'], period
            if period and (key not in best or row[mark] > best[key][mark]):
                best[key] = row
    return best


def entry(key, row):
    _, discipline, _, mark, compulsory, period = key
    return {'discipline': discipline, 'mark': mark, 'period': period, 
            'compulsory': COMPULSORY[period] if compulsory else None, 'value': round(row[mark], 3),
            'event': short_name(row['event'], row['year']), 'year': row['year'],
            'phase': None if row['phase'] == ONE_LIST else row['phase']} \
        | {name: True for name in ('small', 'one_source') if row[name]}


def order(best):
    """Discipline, then the mark, then the latest rules first."""
    return (DISCIPLINES.index(best['discipline']), MARKS.index(best['mark']), bool(best['compulsory']), -int(best['period'][:4]))


def athletes(rows):
    found = defaultdict(list)
    for key, row in best_marks(rows, 'wg_id').items():
        found[key[0]].append(entry(key, row))
    return {wg_id: sorted(bests, key=order) for wg_id, bests in found.items()}


def countries(rows, db):
    names = {row['wg_id']: common.display_name(row) for row in db.execute('SELECT * FROM athletes')}
    pages = common.athletes_with_page(db)
    found = defaultdict(list)
    for key, row in best_marks(rows, 'country', common.can_be_a_record).items():
        athlete = {'gender': key[2], 'wg_id': row['wg_id'] if row['wg_id'] in pages else None, 'name': names[row['wg_id']]}
        found[key[0]].append(entry(key, row) | athlete)
    return {country: sorted(records, key=lambda record: (*order(record), record['gender'])) for country, records in sorted(found.items())}


def write_folder(folder, contents):
    """One small file for each athlete or country. The files of the last build go first."""
    for old in (common.SITE_DATA / folder).glob('*.json'):
        old.unlink()
    for name, content in contents.items():
        common.write_site_data(f'{folder}/{name}.json', content)
    return f'site/data/{folder}/ {len(contents)} files'


def build():
    db = common.database()
    rows = performances(db)
    own = {wg_id: {'bests': bests} for wg_id, bests in athletes(rows).items()}
    national = {country: {'records': records} for country, records in countries(rows, db).items()}
    db.close()
    return write_folder(FOLDER, own), write_folder(COUNTRY_FOLDER, national)
