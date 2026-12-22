"""What the official results of each competition (`event_results`) do not have, from the result books and the published lists of places.

The service of World Gymnastics misses whole competitions (the European Championships of 2022, the Asian Games of 2023...), whole events
(the double mini and tumbling of the World Games of 2022) and single athletes. Ranking, recent form, places lost to the country limit and
previews all read `event_results`, so what is missing there is missing in all of them. Only senior competitions that count for medals,
since the first year of the service. A place that the service has is never changed, except the two finals of double mini and tumbling.
"""
from collections import defaultdict, namedtuple

import pandas as pd

from build.book_lists import final_places, places_of
from build.book_places import by_phase, capitals, qualification_places
from build.place_lists import EVENTS
from read_rules import is_regional

FIRST_YEAR = 2009
BOOK = 'result book'   # in the column `source`; a published list has its status there, for example 'one_source'
PHASES = ('qualif', 'semifinal', 'final')
TWO_FINALS = ('DMT', 'TUM')
AGE_CATEGORY = {'TRA': 'Trampoline Senior', 'SYN': 'Trampoline Senior', 'DMT': 'Double-Mini Senior', 'TUM': 'Tumbling Senior'}
CIRCUIT_FINAL = 'World Cup Final'
COLUMNS = ('event_id', 'start', 'event', 'city', 'host', 'age_category', 'category', 'country', 'wg_ids', 'gymnasts',
           'rank_qualif', 'score_qualif', 'rank_semifinal', 'score_semifinal', 'rank_final', 'score_final', 'level', 'year', 'source')

Entry = namedtuple('Entry', 'members name country places source')   # places: {phase: (place, score)}


def members_of(wg_ids):
    return frozenset(str(wg_ids).split('|')) if wg_ids else None


def semifinal_of(phases):
    return phases.get('semifinal') or phases.get('qualification 2') or []


def entry_key(wg_ids, name, country):
    """The same athletes, when all the numbers are known: the books spell a name in more than one way."""
    numbers = (wg_ids or '').split('|')
    return members_of(wg_ids) if all(numbers) and len(numbers) == len(name.split(' / ')) else (name, country)


def entries_in_book(rows, discipline):
    """Every athlete or pair of one event, with the places of the phases. The number of all the members is known, or none is."""
    phases = by_phase(rows)
    listed = {'qualif': qualification_places(phases, discipline), 'semifinal': places_of(semifinal_of(phases)),
              'final': final_places(phases)}
    found = {}
    for phase, places in listed.items():
        for place in places:
            key = entry_key(place.wg_id, place.name, place.country)
            entry = found.setdefault(key, Entry(place.wg_id if isinstance(key, frozenset) else None, place.name, place.country, {}, BOOK))
            if place.place:
                entry.places[phase] = place.place, place.score
    return [entry for entry in found.values() if entry.places]


def entries_in_list(rows):
    """The same for a published list. Final 2 decides the first places and Final 1 the others."""
    decided = sum(row.phase == 'final 2' for row in rows)
    found = {}
    for row in rows:
        if row.phase == 'final 1' and row.rank <= decided:
            continue
        key = entry_key(row.wg_ids, row.name, row.country)
        entry = found.setdefault(key, Entry(row.wg_ids if isinstance(key, frozenset) else None, row.name, row.country, {}, row.status))
        entry.places['qualif' if row.phase == 'qualification' else 'final'] = row.rank, row.score
    return list(found.values())


class Events:
    def __init__(self, db):
        self.db = db
        self.names = {str(wg_id): f'{last.upper()} {first or ""}'.strip()
                      for wg_id, last, first in db.execute('SELECT wg_id, lastname, firstname FROM athletes')}

    def official(self, event_id, category):
        """The rows of an event, also when the service keeps the competition under two numbers (Baku and Minsk 2019)."""
        columns = ', '.join(f'rank_{phase}, score_{phase}' for phase in PHASES)
        return self.db.execute(f"SELECT rowid, wg_ids, {columns} FROM event_results WHERE category = ? AND level = 'senior' AND "
                               "(event_id = ? OR (city, start) IN (SELECT city, start FROM event_results WHERE event_id = ?))",
                               (category, event_id, event_id)).fetchall()

    def add(self, competition, category, discipline, entry):
        name = ' / '.join(self.names.get(member, '') for member in entry.members.split('|')) if entry.members else entry.name
        places = [value for phase in PHASES for value in entry.places.get(phase, (None, None))]
        values = (competition.event_id, competition.first_day, competition.event, competition.city.upper(), competition.country or None,
                  AGE_CATEGORY[discipline], category, entry.country, entry.members, name, *places, 'senior', competition.year, entry.source)
        self.db.execute(f"INSERT INTO event_results({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})", values)

    def complete(self, competition, category, discipline, entries):
        """All the entries of an event that the service does not have. In an event that it has, the ones whose places nobody else has:
        an annulled result is in the book, and in the service the others moved up."""
        rows = self.official(competition.event_id, category)
        known = {members_of(row[1]) for row in rows}
        taken = {(phase, row[2 + 2 * at]) for row in rows for at, phase in enumerate(PHASES)}
        for entry in entries:
            alone = not any((phase, place) in taken for phase, (place, _) in entry.places.items())
            if not rows or (entry.members and members_of(entry.members) not in known and alone):
                self.add(competition, category, discipline, entry)

    def two_finals(self, competition, category, rows, entries):
        """The service gives Final 1 as a semifinal and a place in the final only to the four of Final 2. The eight are finalists, and the
        semifinal is the phase with that name, when there was one. The score of Final 1 stays when there was no semifinal."""
        phases = by_phase(rows)
        if not {'final 1', 'final 2'} <= set(phases):
            return
        had_semifinal = bool(semifinal_of(phases))
        places = {members_of(entry.members): entry.places for entry in entries if entry.members}
        for rowid, wg_ids, *_, rank_final, _ in self.official(competition.event_id, category):
            own = places.get(members_of(wg_ids), {})
            if had_semifinal:
                self.write(rowid, 'semifinal', own.get('semifinal', (None, None)))
            else:
                self.db.execute('UPDATE event_results SET rank_semifinal = NULL WHERE rowid = ?', (rowid,))
            if rank_final is None and 'final' in own:
                self.write(rowid, 'final', own['final'])

    def write(self, rowid, phase, place):
        self.db.execute(f'UPDATE event_results SET rank_{phase} = ?, score_{phase} = ? WHERE rowid = ?', (*place, rowid))


def drop_repeated(db):
    """An event that the service has under two numbers of the same competition counts once."""
    db.execute("""DELETE FROM event_results WHERE level = 'senior' AND year >= ? AND EXISTS (SELECT 1 FROM event_results AS first
                      WHERE first.event_id < event_results.event_id AND first.start = event_results.start
                        AND first.city = event_results.city AND first.category = event_results.category
                        AND first.level = 'senior' AND first.wg_ids = event_results.wg_ids)""", (FIRST_YEAR,))


def catalogue(path):
    """{(kind, year, city): competition} of the senior competitions that count for medals, with the number the official results use."""
    rows = pd.read_csv(path, dtype=str, keep_default_na=False)
    rows['year'] = rows.year.astype(int)
    counted = (rows.counts_for_medals == 'yes') & (rows.event != CIRCUIT_FINAL) & (rows.year >= FIRST_YEAR)
    return {(row.event_type, row.year, capitals(row.city)): row for row in rows[counted].itertuples()}


def official_number(competition):
    """The number that the official results use, when one of the two in competitions.csv is official."""
    for number in (competition.event_id, competition.other_event_id):
        if number.startswith('wg'):
            return int(number.removeprefix('wg'))
    return competition.event_id


def grouped(rows):
    events = defaultdict(lambda: defaultdict(list))
    for row in rows.itertuples():
        events[row.event_id, row.event_type, int(row.year), row.city][row.discipline, row.gender].append(row)
    return events


def complete_events(db, exercises, competitions_file, lists):
    """lists: the published places, as place_lists.py reads them. Where a competition is there, its places never come from its exercises."""
    db.execute("ALTER TABLE event_results ADD COLUMN source TEXT DEFAULT 'official results'")
    drop_repeated(db)
    known = catalogue(competitions_file)
    events = Events(db)
    seniors = exercises[(exercises.level == 'senior') & exercises.gender.isin(['Men', 'Women', 'Mixed'])]
    listed = set(lists.event_id)
    sources = ((grouped(lists[lists.kind != 'team']), True), (grouped(seniors[~seniors.event_id.isin(listed)]), False))
    for found, is_list in sources:
        for (event_id, event_type, year, city), categories in found.items():
            competition = known.get((event_type, year, capitals(city)))
            if competition is None or is_regional(competition.event):   # shown on the pages of the athletes, without points
                continue
            competition = competition._replace(event_id=official_number(competition))
            for (discipline, gender), rows in categories.items():
                category = f'{gender} {EVENTS[discipline]}'
                entries = entries_in_list(rows) if is_list else entries_in_book(rows, discipline)
                if discipline in TWO_FINALS and not is_list:
                    events.two_finals(competition, category, rows, entries)
                events.complete(competition, category, discipline, entries)
