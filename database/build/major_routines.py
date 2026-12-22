"""Completed routines of individual trampoline at the major competitions. Table `major_routines`: one row per exercise done by a senior.

Table `official_finals`: the completed ones of the official results, also where a book has them, for the best marks (performances.py).

The result books come first, with the exercises of the qualification, the semifinal and the final. A competition or a phase that no book has
comes from the official results, where the score of a semifinal or of a final is the score of one exercise. Its qualification stays out:
that score adds two exercises or keeps the best one, so a missed exercise cannot be seen.

A score of zero is an exercise that was not done, and is not counted. Since when, and what a completed routine is: completed_routine.json.
"""
import pandas as pd

from build.performances import SAME_PHASE, SPECIAL, better_half_median
from read_rules import is_regional, rule_json, rule_rows

PHASES = ('qualification', 'semifinal', 'final')
NOT_MAJOR = ('Other international competition', 'Olympic test event')
INTERRUPTED = 'interrupted'                 # beginning of `check` in the result books
COUNT_OF_ELEMENTS = r'^(\d+) elements$'
FROM_ELEMENTS = 'elements printed in the result book'
FROM_FLIGHT = 'estimated from time of flight and horizontal displacement'
FROM_SCORE = 'estimated from the score'
SAME_EXERCISE = ['wg_id', 'event_id', 'phase', 'exercise_no', 'total']   # the book of 2009 prints two athletes twice
COLUMNS = ['wg_id', 'athlete_name', 'country_code', 'gender', 'year', 'event_id', 'event', 'phase', 'total', 'completed',
           'completed_source', 'compulsory', 'difficulty', 'execution', 'time_of_flight', 'horizontal_displacement', 'date']


def exercises_in_books(db, first_year):
    rows = pd.read_sql(f"""SELECT *, score AS total, athlete AS athlete_name, country AS country_code FROM exercises
        WHERE discipline = 'TRA' AND level = 'senior' AND gender IN ('Men', 'Women') AND entry <> 'team member'
        AND score > 0 AND exercise_no IS NOT NULL AND year >= ? AND event_type NOT IN {NOT_MAJOR}""", db, params=(first_year,))
    rows['phase'] = rows.phase.replace(SAME_PHASE)
    rows['compulsory'] = rows.exercise_type.str.startswith(SPECIAL).astype(int)
    rows['event_id'] = rows.event_id.str.removeprefix('wg')
    return rows[rows.phase.isin(PHASES) & ~rows.event.map(is_regional)]


def finals_in_official_results(db, first_year):
    found = []
    for phase in ('semifinal', 'final'):
        found.append(pd.read_sql(f"""SELECT event_id, year, start AS date, event, category, wg_ids AS wg_id, gymnasts AS athlete_name,
            country AS country_code, score_{phase} AS total FROM event_results WHERE level = 'senior' AND score_{phase} > 0
            AND category IN ('Men Individual', 'Women Individual')
            AND source = 'official results' AND year >= ?""", db, params=(first_year,)).assign(phase=phase))
    rows = pd.concat(found, ignore_index=True)
    rows['event_id'], rows['gender'] = rows.event_id.astype(str), rows.category.str.split().str[0]
    major = ~rows.event.str.contains('|'.join(rule_json('major_competitions.json')['never'])) & ~rows.event.map(is_regional)
    return rows[major].assign(compulsory=0)


def without_the_books(official, books, competitions):
    """`competitions`: the second official number of a competition, in competitions.csv."""
    numbers = {}
    for row in competitions.itertuples():
        if row.other_event_id.startswith('wg'):
            numbers[row.other_event_id[2:]] = row.event_id.removeprefix('wg')
            numbers[row.event_id.removeprefix('wg')] = row.event_id.removeprefix('wg')
    known = set(zip(books.event_id, books.gender, books.phase))
    keys = zip(official.event_id.map(lambda number: numbers.get(number, number)), official.gender, official.phase)
    return official[[key not in known for key in keys]]


def judge_completion(rows, rule):
    """Compared only with exercises of the same competition and gender; the score, also of the same phase and kind of exercise."""
    flight = rows.time_of_flight.where(rows.time_of_flight > rule['time_of_flight_of_a_full_routine_above'])
    full_flight = flight.groupby([rows.event_id, rows.gender]).transform('median')
    by_flight = (rows.time_of_flight >= rule['share_of_median_time_of_flight'] * full_flight) & ~(
        rows.horizontal_displacement <= rule['horizontal_displacement_above'])
    full_score = rows.groupby(['event_id', 'gender', 'phase', 'compulsory']).total.transform(better_half_median)
    share = rows.phase.eq('qualification').map({True: rule['share_of_median_score_in_qualification'], False: rule['share_of_median_score']})
    completed = by_flight.where(rows.time_of_flight.notna(), rows.total >= share * full_score)
    source = pd.Series(FROM_SCORE, index=rows.index).mask(rows.time_of_flight.notna(), FROM_FLIGHT)
    # '9 elements' is a count. A list of numbers is the deduction of each element: the flight already tells when it stops early.
    elements = pd.to_numeric(rows.elements.str.extract(COUNT_OF_ELEMENTS)[0])
    interrupted = rows['check'].fillna('').str.startswith(INTERRUPTED)
    completed = completed.mask(elements.notna(), elements >= rule['elements_of_a_full_routine']).mask(interrupted, False)
    return completed.astype(int), source.mask(elements.notna() | interrupted, FROM_ELEMENTS)


def save_table(db, name, rows):
    rows = rows[rows.wg_id.str.isdigit() & ~rows.duplicated(SAME_EXERCISE)].reindex(columns=COLUMNS).assign(discipline='TRA')
    rows['wg_id'] = rows.wg_id.astype(int)
    rows['olympic_cycle'] = rows.date.map({date: cycle_of(date) for date in rows.date.unique()})
    rows.to_sql(name, db, index=False)


def judged(rows, rule):
    rows = rows.reset_index(drop=True)
    rows['completed'], rows['completed_source'] = judge_completion(rows, rule)
    return rows


def cycle_of(date):
    """A cycle ends on the closing day of its Games (decided by the owner on 20 December 2026)."""
    return next((cycle['cycle'] for cycle in rule_rows('olympic_cycles.csv') if date <= cycle['last_day']), 'after 2028')


def save_major_routines(db, competitions_file):
    rule = rule_json('completed_routine.json')
    books = exercises_in_books(db, rule['first_year'])
    competitions = pd.read_csv(competitions_file, dtype=str, keep_default_na=False)
    official = finals_in_official_results(db, rule['first_year']).reindex(columns=books.columns)
    not_in_books = without_the_books(official, books, competitions)
    save_table(db, 'major_routines', judged(pd.concat([books, not_in_books]), rule))
    finals = judged(official.astype(books.dtypes), rule)
    save_table(db, 'official_finals', finals[finals.completed == 1])
