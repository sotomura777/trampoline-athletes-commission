"""The country each athlete represented on the day of each result (decided by the owner on 22 December 2026).

The official profiles only have the country of today. The official results have the country of the day, but no common number with the
profiles, so the result is found by athlete, year, category and places. Table `represented`: one row per result.
found_in says how the country was found: `result` (that result), `year` (other results of the same athlete in that year),
`book` (the result book of that competition), `history` (the lists of old World Championships and World Games),
`nearest year`, or `profile` (no official result says a country).
"""
from collections import defaultdict

from read_rules import rule_rows


class Countries:
    """What is printed in a result, turned into the country that the result counts for."""

    def __init__(self):
        self.printed = {row['printed']: row['counts_for'] for row in rule_rows('represented_country.csv')}
        self.former = {row['former']: row['later'].split() for row in rule_rows('former_countries.csv')}

    def counts_for(self, printed, today):
        """today: the country of the profile."""
        if printed in self.former and printed not in self.printed:
            later = self.former[printed]
            return later[0] if len(later) == 1 else today
        country = self.printed.get(printed, printed)
        return today if country == 'athlete' else country


def official_countries(db, countries, today):
    """The countries of each athlete in the official results: by exact result and by year."""
    by_result, by_year = defaultdict(set), defaultdict(set)
    rows = db.execute('SELECT wg_ids, country, year, category, rank_final, rank_qualif FROM event_results WHERE wg_ids IS NOT NULL')
    for wg_ids, printed, year, category, final, qualification in rows:
        for wg_id in (int(text) for text in str(wg_ids).split('|') if text.isdigit() and int(text) in today):
            country = countries.counts_for(printed, today[wg_id])
            by_result[wg_id, year, category, final, qualification].add(country)
            by_year[wg_id, year].add(country)
    return by_result, by_year


def history_countries(db, countries, today):
    rows = db.execute('''SELECT m.wg_id, c.year, p.country FROM history_members m JOIN history_places p USING(place_id)
        JOIN history_competitions c USING(history_id) WHERE m.wg_id IS NOT NULL''')
    found = defaultdict(set)
    for wg_id, year, printed in rows:
        found[wg_id, year].add(countries.counts_for(printed, today[wg_id]))
    return found


def years_of(*sources):
    """wg_id -> {year: country}, only for the years with one country."""
    known = defaultdict(dict)
    for source in sources:
        for (wg_id, year), found in source.items():
            if len(found) == 1:
                known[wg_id][year] = next(iter(found))
    return known


def save_represented(db):
    today = dict(db.execute('SELECT wg_id, country_code FROM athletes'))
    countries = Countries()
    by_result, by_year = official_countries(db, countries, today)
    history = history_countries(db, countries, today)
    books = {(wg_id, competition_id, category): countries.counts_for(printed, today[wg_id]) for wg_id, competition_id, category, printed
             in db.execute('SELECT wg_id, competition_id, category, country FROM book_places') if printed and wg_id in today}
    in_books = defaultdict(set)
    for wg_id, year, printed in db.execute('SELECT wg_id, year, b.country FROM book_places b JOIN competitions USING(competition_id)'):
        if printed and wg_id in today:
            in_books[wg_id, year].add(countries.counts_for(printed, today[wg_id]))
    known_years = years_of(history, in_books, by_year)

    def country_of(wg_id, competition_id, year, category, final, qualification):
        exact = by_result.get((wg_id, year, category, final, qualification), ())
        book = books.get((wg_id, competition_id, category))
        if len(exact) != 1 and book:
            return book, 'book'
        for found, where in ((exact, 'result'), (by_year.get((wg_id, year), ()), 'year'), (history.get((wg_id, year), ()), 'history')):
            if len(found) == 1:
                return next(iter(found)), where
        years = known_years.get(wg_id)
        if years:
            return years[min(years, key=lambda known: (abs(known - year), known))], 'nearest year'
        return today[wg_id], 'profile'

    db.execute('''CREATE TABLE represented (wg_id INTEGER, competition_id INTEGER, category TEXT, country TEXT, found_in TEXT,
        PRIMARY KEY (wg_id, competition_id, category))''')
    rows = db.execute('''SELECT DISTINCT r.wg_id, r.competition_id, r.category, c.year, r.rank_final, r.rank_qualif
        FROM results r JOIN competitions c USING(competition_id) JOIN athletes USING(wg_id)''').fetchall()
    db.executemany('INSERT INTO represented VALUES (?, ?, ?, ?, ?)',
                   [(wg_id, competition_id, category, *country_of(wg_id, competition_id, year, category, final, qualification))
                    for wg_id, competition_id, category, year, final, qualification in rows])
