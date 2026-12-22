"""Every completed exercise that can be a personal best or a national record, from every source. Table `performances`.

One row per exercise of a senior in an individual list or in a team final. In which rules each mark belongs: record_periods.py.
Competitions that are not major count here and only here (decided by the owner on 22 December 2026). The result books come first; what they
do not have comes from the older extraction of the qualifications and from the official results, where a score may have no components.
"""
import pandas as pd

from build.represented import Countries
from read_rules import rule_json

MARKS = ['total', 'execution', 'difficulty', 'time_of_flight', 'horizontal_displacement']
COLUMNS = ['wg_id', 'discipline', 'gender', 'country', 'year', 'date', 'event', 'city', 'phase', 'compulsory', *MARKS, 'one_source']
NOT_SURE = ('interrupted', 'not verified', 'printed total differs')   # beginnings of `check` in the result books
SPECIAL = 'first exercise'                                            # beginning of `exercise_type` of the compulsory routine
ONE_SOURCE = 'one source: '                                             # in `check`: no official sheet was found
SAME_PHASE = {'qualification 2': 'semifinal', 'final 1': 'final', 'final 2': 'final'}
DISCIPLINES = {'Individual': 'TRA', 'Double-Mini': 'DMT', 'Tumbling': 'TUM'}


def better_half_median(scores):
    return scores[scores >= scores.median()].median()


def completed(exercises, rule):
    """In trampoline an exercise that stopped early has no best. Estimated from the time of flight or, without it, from the score."""
    group = exercises.groupby(['event_id', 'gender'])
    flight = exercises.time_of_flight.where(exercises.time_of_flight > rule['time_of_flight_of_a_full_routine_above'])
    full_flight = flight.groupby([exercises.event_id, exercises.gender]).transform('median')
    full_score = group.total.transform(better_half_median)
    by_flight = exercises.time_of_flight >= rule['share_of_median_time_of_flight'] * full_flight
    by_score = exercises.time_of_flight.isna() & (exercises.total >= rule['share_of_median_score'] * full_score)
    return (exercises.discipline != 'TRA') | by_flight | by_score


def from_books(db):
    rows = pd.read_sql("SELECT *, score AS total FROM exercises WHERE level = 'senior' AND discipline != 'SYN' AND score > 0 "
                       "AND wg_id != '' AND wg_id NOT LIKE '%|%'", db)
    rows = rows[~rows['check'].str.startswith(NOT_SURE)].copy()
    rows['compulsory'] = rows.exercise_type.str.startswith(SPECIAL).astype(int)
    rows['phase'] = rows.phase.replace(SAME_PHASE)
    rows['one_source'] = rows['check'].str.contains(ONE_SOURCE, regex=False).astype(int)
    # Coimbra, Riccione, Santarém, Loulé and Cascais print the bonus of the exercise in a column of its own: it is part of the difficulty
    rows['difficulty'] = (rows.difficulty + rows.bonus.fillna(0)).round(3)
    parts = [part for _, part in rows.groupby(['discipline', 'compulsory'])]
    rule = rule_json('completed_routine.json')
    return pd.concat([part[completed(part, rule)] for part in parts])


def from_qualification_lists(db):
    """Trampoline semifinals and finals of the official results, and the older extraction of the qualifications of the Europeans."""
    routines = pd.read_sql('''SELECT m.*, m.country_code AS country, 
            (SELECT city FROM event_results e WHERE e.event_id = m.event_id) AS city
        FROM official_finals m''', db)
    passes = pd.read_sql('''SELECT *, country_code AS country, 'European Championships' AS event, 'qualification' AS phase
        FROM europeans_qualification_routines WHERE discipline IN ('DMT', 'TUM') AND wg_id IS NOT NULL AND total > 0''', db)
    return pd.concat([routines, passes.assign(gender=passes.gender.str.title())])


def from_published_lists(db):
    """Trampoline finals of competitions without a result book: the final starts from zero and is one exercise."""
    rows = pd.read_sql("""SELECT wg_ids AS wg_id, category, country, year, start AS date, event, city, score_final AS total,
            source = 'one_source' AS one_source FROM event_results
            WHERE level = 'senior' AND category IN ('Men Individual', 'Women Individual')
            AND source NOT IN ('official results', 'result book') AND wg_ids IS NOT NULL AND score_final > 0""", db)
    rows['full'] = rows.groupby([rows.event, rows.city, rows.year, rows.category]).total.transform(better_half_median)
    rows = rows[rows.total >= rule_json('completed_routine.json')['share_of_median_score'] * rows.full]
    return rows.assign(discipline='TRA', phase='final', gender=rows.category.str.split().str[0])


def from_official_scores(db, rules):
    """Since the score of a phase is the score of one exercise, the official results are enough for the score."""
    results = pd.read_sql("SELECT * FROM event_results WHERE level = 'senior' AND year >= ? AND wg_ids NOT LIKE '%|%' "
                          "AND source = 'official results'", db,   # the exercises of the books are read one by one
                          params=(rules['single_routine_scores_from'],))
    results[['gender', 'kind']] = results.category.str.split(n=1, expand=True)
    results['discipline'] = results.kind.map(DISCIPLINES)
    results = results[results.discipline.notna()].rename(columns={'wg_ids': 'wg_id', 'start': 'date'})
    phases = {'qualification': 'score_qualif', 'semifinal': 'score_semifinal', 'final': 'score_final'}
    found = pd.concat([results.assign(phase=phase, total=results[column]) for phase, column in phases.items()])
    first_final = (found.phase == 'semifinal') & found.rank_semifinal.isna()   # Final 1, in a competition without a semifinal
    found.loc[first_final, 'phase'] = 'final'
    found = found[(found.phase != 'qualification') | (found.discipline == 'TRA')]   # the other two still add up two passes
    return found[found.total >= found.discipline.map(rules['smallest_score_shown'])]


def whole_date(date, year):
    """Some books only have the year or the month: the first day stands for them, used for the order."""
    known = date if isinstance(date, str) and date else str(year)
    return known + '0000-01-01'[len(known):]


def with_country_of_the_day(rows, db):
    today = dict(db.execute('SELECT wg_id, country_code FROM athletes'))
    known, countries = set(today.values()), Countries()

    def country(printed, wg_id):
        found = countries.counts_for(printed, today[wg_id])
        return found if found in known else today[wg_id]

    rows = rows[rows.wg_id.isin(today)].copy()
    rows['country'] = [country(printed, wg_id) for printed, wg_id in zip(rows.country, rows.wg_id)]
    return rows


def without_impossible_marks(rows, rules):
    limits = rules['plausible_maximum']
    for mark in MARKS:
        most = rows.discipline.map(lambda discipline: limits[discipline].get('score' if mark == 'total' else mark))
        values = pd.to_numeric(rows[mark])
        rows[mark] = values.where((values > 0) & (values <= most))
    for case in rules['left_out']:
        rows.loc[(rows.wg_id == case['wg_id']) & (rows.year == case['year']), case['metric']] = None
    return rows


def save_performances(db):
    rules = rule_json('share_cards.json')
    parts = [from_books(db), from_qualification_lists(db), from_published_lists(db), from_official_scores(db, rules)]
    rows = pd.concat([part.reindex(columns=COLUMNS).astype(object) for part in parts], ignore_index=True)
    rows['wg_id'] = rows.wg_id.astype(int)
    rows['compulsory'] = rows.compulsory.fillna(0).astype(int)
    rows['one_source'] = rows.one_source.fillna(0).astype(int)
    rows['date'] = [whole_date(date, year) for date, year in zip(rows.date, rows.year)]
    rows = without_impossible_marks(with_country_of_the_day(rows, db), rules)
    rows.to_sql('performances', db, index=False)
    db.execute('CREATE INDEX i_performances ON performances(wg_id, discipline)')
