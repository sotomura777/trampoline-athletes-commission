"""Places of the result books that the official profiles do not have: most European Championships until 2014 and in 2022, the World Cups
of Coimbra and Arosa in 2022 and single athletes missing elsewhere. The same goes for the places missing in `event_results`.
The published lists of World Cup stages and games (place_lists.py) are added the same way, before the books.

A place that the profile already has is never changed here. Only senior competitions that count for medals
(`counts_for_medals` in database/sources/competitions.csv), and only athletes whose official profile was collected.
Table `book_places`: one row per athlete and event, with the country printed on that day.
"""
import re
import unicodedata
from collections import defaultdict

import pandas as pd

from build.book_lists import final_places, places_of, team_places
from build.history import EUROPEANS, places_with_athlete, save_result
from build.place_lists import COLUMNS, EVENTS, TEAMS, places_in_list, read_place_lists
from read_rules import is_regional, rule_json

REGIONAL_FAMILIES = ('Other Regional Championships / Games', 'Pacific Rim Championships')
FAMILIES = {   # kind of competition in the research -> family of the official profiles
    'World Championships': ('World Championships',), 'World Games': ('The World Games',), 'Olympic Games': ('Olympic Games',),
    'European Championships': ('Continental Championships',), 'Other continental championships': ('Continental Championships',),
    'World Cup': ('World Cup', 'World / Challenge Cup', 'World Cup qualifying for OG'),
    'Multi-sport games': ('Multisport Events / Games', 'Continental Games'), 'Olympic test event': ('Test Events Olympic Games',),
}
QUALIFICATION = rule_json('qualification_score.json')
CIRCUIT_FINAL = 'World Cup Final'   # its winner is not a medallist: see history.py


def capitals(text):
    """St Petersburg and St-Petersburg are the same city."""
    letters = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode().upper()
    return re.sub('[^A-Z]', '', letters)


def by_phase(rows):
    """The exercises of athletes and pairs, without the ones of the team events."""
    phases = defaultdict(list)
    for row in rows:
        if row.entry != 'team member' and row.phase != 'team final':
            phases[row.phase].append(row)
    return phases


def partial_lists(folder):
    """The qualifications of which only a part of the list is known: a place there counts only when it is printed."""
    rows = pd.read_csv(folder / 'partial_lists.csv', dtype=str, keep_default_na=False)
    return set(rows[['event_id', 'discipline', 'gender']].itertuples(index=False, name=None))


def printed_only(entries, rows):
    printed = {row.athlete for row in rows if row.rank}
    return [entry if entry.name in printed else entry._replace(place=None) for entry in entries]


def disputed_places(db):
    """(competition, event) -> places that the sources give to different athletes: they stay out, whichever sheet has them."""
    found = defaultdict(set)
    for history_id, gender, discipline, place in db.execute("""SELECT history_id, gender, discipline, rank FROM history_places
            WHERE status = 'disputed' AND kind <> 'team'"""):
        found[history_id, f'{gender} {EVENTS[discipline]}'].add(place)
    return found


def qualification_places(phases, discipline):
    rows = phases.get('qualification') or phases.get('all exercises') or []
    best = rows and rows[0].year >= QUALIFICATION['best_exercise_counts_since'] and discipline in QUALIFICATION['disciplines']
    return places_of(rows, max if best else sum)


def places_of_event(rows, discipline, gender, partial=False, disputed=()):
    """(category, is_team, wg_id, country, final place, final score, qualification place, qualification score) of one event."""
    phases = by_phase(rows)
    found = defaultdict(dict)
    final, qualification = final_places(phases), qualification_places(phases, discipline)
    final = [entry for entry in final if entry.place not in disputed]
    if partial:
        qualification = printed_only(qualification, phases['qualification'])
    if 'qualification' not in phases:   # one list for everything: a finalist has no place of the qualification
        finalists = {entry.name for entry in final}
        qualification = [entry for entry in qualification if entry.name not in finalists]
    for kind, entries in (('final', final), ('qualification', qualification)):
        for entry in entries:
            for wg_id in entry.wg_id.split('|'):
                if wg_id and entry.place:
                    found[int(wg_id), entry.country][kind] = (entry.place, entry.score)
    nothing = (None, None)
    for (wg_id, country), places in found.items():
        yield (f'{gender} {EVENTS[discipline]}', 0, wg_id, country, *places.get('final', nothing), *places.get('qualification', nothing))
    if discipline in TEAMS:
        for wg_id, country, place in team_places([row for row in rows if row.phase == 'team final']):
            if wg_id:
                yield (f'{gender} {TEAMS[discipline]}', 1, int(wg_id), country, place, None, None, None)


class Competitions:
    """The competition of the official profiles where each book belongs. Creates the ones that no profile has."""

    def __init__(self, db):
        self.db = db

    def find(self, book, category=None):
        """category: tells apart the two halves of a World Cup of 2019 (Baku, Minsk), one for the Olympic event and one for the others."""
        families = FAMILIES[book.event_type]
        level = 'regional' if is_regional(book.event) else 'senior'
        if level == 'regional':
            families = [*families, *REGIONAL_FAMILIES]
        rows = self.db.execute(f"""SELECT competition_id, name FROM competitions c WHERE level = ? AND year = ?
            AND family IN ({','.join('?' * len(families))}) AND EXISTS
            (SELECT 1 FROM results r WHERE r.competition_id = c.competition_id AND r.discipline IS NOT NULL)""",
                               (level, int(book.year), *families)).fetchall()
        here = [number for number, name in rows if capitals(book.city)[:8] in capitals(name)]
        if len(here) > 1 and category:
            here = [number for number in here if self.db.execute('SELECT 1 FROM results WHERE competition_id = ? AND category = ?',
                                                                 (number, category)).fetchone()]
        assert len(here) <= 1, f'two competitions of the profiles for {book.event_id}: {here}'
        return here[0] if here else self.create(book, families[0], level)

    def create(self, book, family, level):
        number = self.db.execute('SELECT MAX(competition_id) + 1 FROM competitions').fetchone()[0]
        year = '' if str(book.year) in book.event else f' {book.year}'
        country = f' ({book.country})' if book.country else ''
        self.db.execute("""INSERT INTO competitions(competition_id, family, year, name, host_country_code, level)
            VALUES (?, ?, ?, ?, ?, ?)""", (number, family, int(book.year),
                                                      f'{book.event}{year} {book.city.upper()}{country}', book.country or None, level))
        return number


def add_missing(db, exercises, sources):
    """Fills `book_places`, and `results` where the profile has nothing."""
    profiles = {wg_id for wg_id, in db.execute('SELECT wg_id FROM athletes WHERE profile_downloaded = 1')}
    counted = pd.read_csv(sources / 'competitions.csv', dtype=str, keep_default_na=False)
    counted = counted[(counted.counts_for_medals == 'yes') & (counted.event != CIRCUIT_FINAL)]
    known = {(row.event_type, int(row.year), capitals(row.city)): row for row in counted.itertuples()}
    db.execute('''CREATE TABLE book_places(event_id TEXT, competition_id INTEGER, wg_id INTEGER, category TEXT, country TEXT,
        rank_final INTEGER, score_final REAL, rank_qualif INTEGER, score_qualif REAL, PRIMARY KEY(event_id, wg_id, category))''')
    db.execute('CREATE INDEX i_result ON results(wg_id, competition_id, category)')
    competitions = Competitions(db)
    add_europeans(db, known, competitions)
    listed = add_lists(db, known, competitions, read_place_lists(sources / 'places'), profiles)
    partial, disputed = partial_lists(sources), disputed_places(db)
    seniors = exercises[(exercises.level == 'senior') & exercises.gender.isin(['Men', 'Women', 'Mixed'])]
    events = defaultdict(lambda: defaultdict(list))
    for row in seniors.itertuples():
        events[row.event_id, row.event_type, row.year, row.city][row.discipline, row.gender].append(row)
    for (event_id, event_type, year, city), lists in events.items():
        book = known.get((event_type, int(year), capitals(city)))
        if book is None:
            continue
        for (discipline, gender), rows in lists.items():
            complete_event_results(db, event_id, f'{gender} {EVENTS[discipline]}', by_phase(rows), discipline)
        if event_id in listed:
            continue
        places = [place for (discipline, gender), rows in lists.items()
                  for place in places_of_event(rows, discipline, gender, (event_id, discipline, gender) in partial,
                                               disputed[event_id, f'{gender} {EVENTS[discipline]}']) if place[2] in profiles]
        book = book._replace(event_id=event_id)
        found = {category: competitions.find(book, category) for category in dict.fromkeys(place[0] for place in places)}
        for place in places:
            save_place(db, event_id, found[place[0]], 'official', *place)


def add_lists(db, known, competitions, lists, profiles):
    """The places of database/sources/places/. Returns the competitions that were there, with places or not."""
    lists[COLUMNS].to_sql('listed_places', db, index=False)
    for event_id, rows in lists.groupby('event_id', sort=False):
        first = rows.iloc[0]
        found = [(place, status) for place, status in places_in_list(list(rows.itertuples())) if place[2] in profiles]
        competition_id = competitions.find(known[first.event_type, first.year, capitals(first.city)]._replace(event_id=event_id))
        for place, status in found:
            save_place(db, event_id, competition_id, status, *place)
    return set(lists.event_id)


def add_europeans(db, known, competitions):
    """The teams, and the tumbling medals that no result book has: database/sources/history/. They come first, so they are the ones kept."""
    for history_id, year, city in db.execute('SELECT history_id, year, city FROM history_competitions WHERE family = ?',
                                             (EUROPEANS,)).fetchall():
        places = places_with_athlete(db, history_id)
        if places:
            competition_id = competitions.find(known[EUROPEANS, year, capitals(city)])
            for wg_id, discipline, gender, is_team, *place in places:
                save_result(db, wg_id, competition_id, discipline, gender, is_team, place)


def save_place(db, event_id, competition_id, status, category, is_team, wg_id, country, *places):
    db.execute('INSERT OR IGNORE INTO book_places VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
               (event_id, competition_id, wg_id, category, country, *places))
    result = db.execute('SELECT rank_final, rank_qualif FROM results WHERE wg_id = ? AND competition_id = ? AND category = ?',
                        (wg_id, competition_id, category)).fetchone()
    key = (wg_id, competition_id, category)
    if result is None:
        gender, event = category.split(' ', 1)
        discipline = next(code for code in EVENTS if event in (EVENTS[code], TEAMS.get(code)))
        db.execute("""INSERT INTO results(wg_id, competition_id, category, discipline, gender, is_team, is_olympic_event,
            rank_final, score_final, rank_qualif, score_qualif, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                   (*key, discipline, gender, is_team, int(category in ('Men Individual', 'Women Individual')), *places, status))
        return
    if result[0] is None and places[0] is not None:
        db.execute('UPDATE results SET rank_final = ?, score_final = ?, status = COALESCE(?, status) '
                   'WHERE wg_id = ? AND competition_id = ? AND category = ?',
                   (*places[:2], status if status == 'one_source' else None, *key))
    if result[1] is None and places[2] is not None:
        db.execute('UPDATE results SET rank_qualif = ?, score_qualif = ? WHERE wg_id = ? AND competition_id = ? AND category = ?',
                   (*places[2:], *key))


def complete_event_results(db, event_id, category, phases, discipline):
    """`event_results` has the athletes of some events without any place: the whole phase comes from the book, or nothing."""
    listed = db.execute("""SELECT rowid, wg_ids, rank_qualif, rank_semifinal, rank_final FROM event_results
        WHERE event_id = ? AND category = ? AND level = 'senior'""", (event_id.removeprefix('wg'), category)).fetchall()
    rowids = {frozenset(str(wg_ids).split('|')): rowid for rowid, wg_ids, *_ in listed}
    semifinal = phases.get('semifinal') or phases.get('qualification 2') or []
    book = {'qualif': qualification_places(phases, discipline), 'semifinal': places_of(semifinal), 'final': final_places(phases)}
    for position, (name, entries) in enumerate(book.items(), 2):
        if any(row[position] is not None for row in listed):
            continue
        for entry in entries:
            db.execute(f'UPDATE event_results SET rank_{name} = ?, score_{name} = ? WHERE rowid = ?',
                       (entry.place, entry.score, rowids.get(frozenset(entry.wg_id.split('|')))))
