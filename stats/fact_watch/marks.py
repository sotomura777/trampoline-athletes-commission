"""Marks and routines: the highest difficulty, the longest flight, the perfect tens, the runs without a failed routine, climbs."""
from collections import defaultdict

from stats import common
from stats.fact_watch.titles import chosen, reached

PERFECT = 10
BIG = ('worlds', 'olympics')
TENS = """SELECT DISTINCT wg_id, event_id, phase, exercise_no, event FROM exercises
    WHERE horizontal_displacement = ? AND discipline = 'TRA' AND level = 'senior' AND gender IN ('Women', 'Men')"""


def best_mark(data, mark, discipline, gender, years):
    """The first to reach it is the one who has it; whoever equals it is named too."""
    rows = [row for row in data.performances if (row['discipline'], row['gender'].title()) == (discipline, gender)
            and years[0] <= row['year'] <= years[1] and row[mark] is not None and not row['one_source']]
    value = max(row[mark] for row in rows)
    return round(value, 3), {str(row['wg_id']): data.names.label(str(row['wg_id'])) for row in rows if row[mark] == value}


def longest_flight(data, gender):
    """Of any trampoline routine in the result books, the compulsory one of until 2021 included."""
    rows = data.db.execute("""SELECT wg_id, time_of_flight FROM exercises WHERE discipline = 'TRA' AND level = 'senior' AND gender = ?
        AND wg_id <> '' AND "check" NOT LIKE 'not verified%' AND "check" NOT LIKE 'printed total differs%' """, (gender,)).fetchall()
    value = max(row['time_of_flight'] or 0 for row in rows)
    return value, {row['wg_id']: data.names.label(row['wg_id']) for row in rows if row['time_of_flight'] == value}


def perfect_tens(data, final_of_worlds=False):
    """The routines with 10.0 of horizontal displacement, in every senior competition we have."""
    found = defaultdict(int)
    for row in data.db.execute(TENS, (PERFECT,)):
        if not final_of_worlds or (row['phase'] == 'final' and common.major_kind(row['event']) == 'worlds'):
            found[row['wg_id']] += 1
    return sum(found.values()), {who: f'{data.names.label(who)} {count}' for who, count in found.items()}


def careers_of_routines(data, country=None):
    """{athlete: [1 or 0 for each routine at Worlds and Olympic Games]}, the oldest first."""
    found = defaultdict(list)
    for row in data.db.execute('SELECT * FROM major_routines ORDER BY date, rowid'):
        if common.major_kind(row['event']) in BIG and country in (None, data.names.countries.get(str(row['wg_id']))):
            found[str(row['wg_id'])].append(row['completed'])
    return found


def never_failed(data, record):
    """Who completed every routine and reached the record. The table begins in 2009, so an older record is written in the rule."""
    return reached({who: len(done) for who, done in careers_of_routines(data).items() if all(done)}, record, data)


def completed_in_a_row(data, record, country=None):
    best = {}
    for who, done in careers_of_routines(data, country).items():
        runs = ''.join(map(str, done)).split('0')
        best[who] = max(map(len, runs))
    return reached(best, record, data)


def closest_final(data, where):
    """The smallest margin between the first and the second, without ties."""
    margins = {}
    finals = defaultdict(dict)
    for final in chosen(data, where, (1, 2)):
        finals[final.year, final.gender].setdefault(final.rank, final)
    for (year, _), places in finals.items():
        if len(places) == 2 and places[1].score and places[2].score:
            margin = round(places[1].score - places[2].score, 3)
            if margin > 0:
                margins[f'{year} {places[1].members[0]}'] = (margin, data.names.label(places[1].members[0]))
    least = min(margin for margin, _ in margins.values())
    return least, {who: name for who, (margin, name) in margins.items() if margin == least}


def biggest_climb(data, where):
    """The champion who was in the lowest place of the qualification."""
    starts = {f'{final.start} {final.members[0]}': (final.qualification, data.names.label(final.members[0]))
              for final in chosen(data, where, (1,)) if final.qualification}
    lowest = max(place for place, _ in starts.values())
    return lowest, {who: name for who, (place, name) in starts.items() if place == lowest}
