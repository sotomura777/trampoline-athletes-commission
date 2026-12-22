"""The sport in numbers: how many athletes and countries compete, and how the marks of the best eight move from one edition to the next.

Seniors, the first round of the European and of the World Championships, one discipline at a time, women and men apart. In synchronised a
pair is one entry. Writes site/data/sport_numbers.json; the years and the marks are in database/rules/sport_numbers.json.
"""
from collections import Counter, defaultdict
from statistics import mean

from stats import common

RULES = common.rule_json('sport_numbers.json')
GENDERS = ('Women', 'Men')
BOOKS = """SELECT year, discipline, gender, COALESCE(NULLIF(wg_id, ''), athlete) AS who, country, CAST(rank AS INTEGER) AS place,
        score, difficulty, execution, time_of_flight, synchronisation
    FROM exercises WHERE level = 'senior' AND phase = 'qualification' AND event_type = ? AND year >= ? AND gender IN ('Women', 'Men')"""
# The books of the Europeans in our database miss 2018: its qualification comes from the lists of the European federation.
LISTS = """SELECT year, discipline, gender, COALESCE(wg_id, athlete_name) AS who, country_code AS country, q_rank AS place,
        total AS score, difficulty, execution, time_of_flight, NULL AS synchronisation
    FROM europeans_qualification_routines WHERE year >= ?"""


def entries(db, competition):
    """{(discipline, gender): {year: {who: [their routines]}}}."""
    rows = [dict(row) for row in db.execute(BOOKS, (competition['event_type'], competition['from']))]
    if competition['event_type'] == 'European Championships':
        in_books = {(row['year'], row['discipline']) for row in rows}
        rows += [dict(row) for row in db.execute(LISTS, (competition['from'],)) if (row['year'], row['discipline']) not in in_books]
    found = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in rows:
        found[row['discipline'], row['gender']][row['year']][row['who']].append(row)
    return found


def countries_of(athletes):
    return {routines[0]['country'] for routines in athletes.values()} - set(RULES['neutral'])


def best_eight(athletes):
    return [routines for routines in athletes.values() if routines[0]['place'] and 1 <= routines[0]['place'] <= RULES['top']]


def mark_of(routines, mark):
    """The highest difficulty of an athlete; every other mark comes from the routine with the best score."""
    if mark == 'difficulty':
        return max((routine[mark] for routine in routines if routine[mark] is not None), default=None)
    return max(routines, key=lambda routine: routine['score'] or 0)[mark]


def average(athletes, mark):
    """The average of the best eight, or None when the mark of one of them is not known."""
    values = [mark_of(routines, mark) for routines in best_eight(athletes)]
    return round(mean(values), 2) if len(values) >= RULES['top'] and None not in values else None


def known_average(athletes, discipline, mark, year):
    """The marks of some early years do not follow the later scale and we did not find why: they are not shown."""
    return average(athletes, mark) if year >= RULES['shown_from'].get(discipline, {}).get(mark, 0) else None


def home_country(routine, home):
    """An athlete without a flag counts for the country of the profile, as in the medals of the countries."""
    if routine['country'] not in RULES['without_flag']:
        return routine['country']
    return home.get(str(routine['who']).split('|')[0], routine['country'])


def top_countries(by_year, home):
    """How many times each country had an athlete among the best eight, all the editions together."""
    places = Counter(home_country(routines[0], home) for athletes in by_year.values() for routines in best_eight(athletes))
    order = sorted(places.items(), key=lambda pair: (-pair[1], pair[0]))
    return [{'country': country, 'places': number} for country, number in order[:RULES['countries_shown']]]


def segments(discipline, mark, years):
    """The years cut where the scale of the mark changed: values of two parts cannot be compared."""
    changes = RULES['scale_changes'][discipline].get(mark, [])
    parts = defaultdict(list)
    for place, year in enumerate(years):
        parts[sum(change <= year for change in changes)].append(place)
    return list(parts.values())


def chart(name, years, value, discipline):
    """A line for women and one for men: one value per edition, None when it is not known. Editions before the first value are left out."""
    lines = {gender: [value(gender, year) for year in years] for gender in GENDERS}
    first = next((place for place in range(len(years)) if any(lines[gender][place] is not None for gender in GENDERS)), None)
    if first is None:
        return None
    shown = years[first:]
    return {'name': name, 'years': shown} | {gender: line[first:] for gender, line in lines.items()} | {
        'parts': segments(discipline, name, shown), 'codes': [code for code in RULES['codes'] if shown[0] < code <= shown[-1]]}


def numbers_of(found, discipline, home):
    years = sorted({year for gender in GENDERS for year in found[discipline, gender]})
    of = {gender: found[discipline, gender] for gender in GENDERS}
    charts = {
        'evolution': [chart('athletes', years, lambda gender, year: len(of[gender][year]) or None, discipline),
                      chart('countries', years, lambda gender, year: len(countries_of(of[gender][year])) or None, discipline)],
        'scores': [chart(mark, years, lambda gender, year, mark=mark: known_average(of[gender][year], discipline, mark, year), discipline)
                   for mark in RULES['marks'][discipline]],
    }
    return {view: [one for one in listed if one] for view, listed in charts.items()} | {
        'top': {'from': years[0], 'to': years[-1]} | {gender: top_countries(of[gender], home) for gender in GENDERS}}


def collect(db):
    home = {str(wg_id): country for wg_id, country in db.execute('SELECT wg_id, country_code FROM athletes')}
    content = {}
    for scope, competition in RULES['competitions'].items():
        found = entries(db, competition)
        content[scope] = {'name': competition['name'], 'notes': RULES['notes'][scope],
                          'disciplines': {discipline: numbers_of(found, discipline, home) for discipline in RULES['marks']}}
    return content


def build():
    db = common.database()
    content = collect(db)
    db.close()
    return common.write_site_data('sport_numbers.json', content)
