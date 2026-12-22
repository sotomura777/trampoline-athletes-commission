"""Places from before the official results database: World Championships 1964-2007, World Cup Finals 1993-2008, World Games 1981-2025.

The Europeans of 1981 to 2024 are here only with their teams and the tumbling medals that no book has. The team all-around of the
World Championships since 2018 (discipline ALL) is one team for every discipline: it belongs to none of them.

Three tables: history_competitions, history_places (one row per athlete, pair or team that got a place) and history_members (one row per
athlete of that place). history_competitions.in_results = 1 marks the competitions that the official profiles already have.

The competitions that the profiles do not have are then added to `competitions` and `results` for the athletes with a profile, so every
statistic counts them without knowing where they came from. Teams, and pairs printed by country only, stay in the history tables.

The winner of a World Cup Final was the champion of the circuit: a title of its own, in `world_cup_titles`, never a medal in `results`.
The second and the third have World Cup medals (decided by the owner on 22 December 2026).

`status` says how well a place is known: official, two_sources, one_source (shown with a warning) or disputed (kept here, never shown).
"""
import re
import unicodedata
from collections import defaultdict

import pandas as pd

from read_rules import rule_rows

EUROPEANS = 'European Championships'   # the places that the result books do not give one by one: book_places.py adds them to `results`
FAMILIES = {name: name for name in ('World Championships', 'World Cup Final', 'The World Games', EUROPEANS)}
SETTLED = {row['printed_name']: int(row['wg_id']) for row in rule_rows('history_names.csv')}   # other spellings, read one by one
COUNTS_AS = {'World Championships': 'World Championships', 'The World Games': 'The World Games', 'World Cup Final': 'World Cup'}
TEAMS = {'TRA': 'Team Trampoline', 'DMT': 'Team Double-Mini', 'TUM': 'Team Tumbling'}
EVENTS = {'TRA': 'Individual', 'SYN': 'Synchro', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}   # names of the official categories
ALL_AROUND = 'Team All-Around'
YOUNGEST, OLDEST = 10, 55   # a namesake outside these ages in the year of the competition is another person


def plain(name):
    """The words of a name without accents, in alphabetical order: some lists print the last name first."""
    letters = unicodedata.normalize('NFKD', str(name)).encode('ascii', 'ignore').decode().lower()
    return ' '.join(sorted(re.findall('[a-z]+', letters)))


def athletes_by_name(athletes):
    genders = {'male': 'Men', 'female': 'Women'}
    found = {}
    for athlete in athletes.itertuples():
        key = (plain(f'{athlete.firstname} {athlete.lastname}'), genders.get(athlete.gender))
        found.setdefault(key, []).append((int(athlete.wg_id), athlete.country_code, athlete.year_of_birth))
    return found


def official_id(name, gender, country, year, known, later_countries):
    """The wg_id of a printed name, only when one athlete alone has that name, gender and a possible country and age."""
    if name in SETTLED:
        return SETTLED[name]
    countries = {country, *later_countries.get(country, [])}
    fits = [wg_id for wg_id, athlete_country, born in known.get((plain(name), gender), [])
            if athlete_country in countries and (pd.isna(born) or YOUNGEST <= year - born <= OLDEST)]
    return fits[0] if len(fits) == 1 else None


def read_places(folder):
    files = [pd.read_csv(path, dtype=str, keep_default_na=False) for path in sorted(folder.glob('*.csv'))]
    places = pd.concat(files, ignore_index=True).fillna('')
    places = places[places.level != 'junior'].reset_index(drop=True)   # seniors apart from juniors: these places are for the senior results
    places['year'] = places.year.astype(int)
    places['family'] = places.event.map(FAMILIES)
    assert places.family.notna().all(), 'a competition of database/sources/history/ has no family'
    places['history_id'] = places.family.str.lower().str.replace(' ', '_') + '_' + places.year.astype(str)
    places.insert(0, 'place_id', range(1, len(places) + 1))
    return places


def members_of(place, known, later_countries):
    """Most teams without a medal are printed by country only, and so are some pairs: those places have no members."""
    if not place.name or (place.kind == 'team' and ' / ' not in place.name):
        return []
    names = place.name.split(' / ')
    printed_ids = place.wg_ids.split('|') if place.wg_ids else [''] * len(names)
    assert len(printed_ids) == len(names), f'names and ids do not match: {place}'
    members = []
    for position, (name, printed_id) in enumerate(zip(names, printed_ids), 1):
        wg_id = int(printed_id) if printed_id else official_id(name, place.gender, place.country, place.year, known, later_countries)
        members.append((place.place_id, position, wg_id, name))
    return members


def save_history(db, folder, athletes, competitions):
    places = read_places(folder)
    known = athletes_by_name(athletes)
    later_countries = {row['former']: row['later'].split() for row in rule_rows('former_countries.csv')}
    already = set(zip(competitions.family, competitions.year))
    db.executescript('''
        CREATE TABLE history_competitions(history_id TEXT PRIMARY KEY, family TEXT, year INTEGER, date TEXT, city TEXT,
            event_id INTEGER, in_results INTEGER);
        CREATE TABLE history_places(place_id INTEGER PRIMARY KEY, history_id TEXT REFERENCES history_competitions, discipline TEXT,
            gender TEXT, kind TEXT, phase TEXT, rank INTEGER, country TEXT, score REAL, note TEXT, source TEXT,
            status TEXT);
        CREATE TABLE history_members(place_id INTEGER REFERENCES history_places, position INTEGER, wg_id INTEGER, name TEXT,
            PRIMARY KEY(place_id, position));
        CREATE INDEX i_history_athlete ON history_members(wg_id);
    ''')
    for history_id, rows in places.groupby('history_id'):
        first = rows.iloc[0]
        event_id = next((int(value.removeprefix('wg')) for value in rows.event_id if value), None)
        in_results = int((first.family, first.year) in already)
        db.execute('INSERT INTO history_competitions VALUES (?,?,?,?,?,?,?)',
                   (history_id, first.family, int(first.year), first.date or None, first.city or None, event_id, in_results))
    columns = ['place_id', 'history_id', 'discipline', 'gender', 'kind', 'phase', 'rank', 'country', 'score', 'note', 'source',
               'status']
    places['rank'] = pd.to_numeric(places['rank'])
    places['score'] = pd.to_numeric(places.score.replace('', None))
    places[columns].to_sql('history_places', db, index=False, if_exists='append')
    members = [member for place in places.itertuples() for member in members_of(place, known, later_countries)]
    db.executemany('INSERT INTO history_members VALUES (?,?,?,?)', members)
    add_to_results(db)


def add_to_results(db):
    """Every place of an athlete with a profile that the profile does not have, in the same tables as the official ones."""
    db.execute('ALTER TABLE results ADD COLUMN status TEXT')
    found = db.execute('''SELECT history_id, family, year, city, in_results FROM history_competitions
        WHERE family <> ? ORDER BY year, family''', (EUROPEANS,)).fetchall()
    for history_id, family, year, city, in_results in found:
        competition_id = competition_of(db, COUNTS_AS[family], year) if in_results else create_competition(db, family, year, city)
        for wg_id, discipline, gender, is_team, *place in places_with_athlete(db, history_id):
            if family != 'World Cup Final' or place[0] != 1:
                save_result(db, wg_id, competition_id, discipline, gender, is_team, place)
        clear_reserves(db, history_id, competition_id)


def clear_reserves(db, history_id, competition_id):
    """In the final of the team all-around only the athletes who competed have the place and the medal (decided by the owner on 22 December
    2026). Some profiles also give it to reserves, who are not in the team printed in the result book."""
    teams = defaultdict(set)
    for rank, wg_id in db.execute('''SELECT p.rank, m.wg_id FROM history_places p JOIN history_members m USING(place_id)
            WHERE p.history_id = ? AND p.discipline = 'ALL' ''', (history_id,)):
        teams[rank].add(wg_id)
    for rank, team in teams.items():
        key = (competition_id, ALL_AROUND, rank)
        named = db.execute('SELECT wg_id FROM results WHERE competition_id = ? AND category = ? AND rank_final = ?', key).fetchall()
        reserves = [(wg_id, *key) for wg_id, in named if wg_id not in team]
        where = 'WHERE wg_id = ? AND competition_id = ? AND category = ? AND rank_final = ?'
        db.executemany(f'DELETE FROM results {where} AND rank_qualif IS NULL', reserves)
        db.executemany(f'UPDATE results SET rank_final = NULL, score_final = NULL {where}', reserves)


def places_with_athlete(db, history_id):
    return db.execute("""SELECT m.wg_id, p.discipline, p.gender, p.kind = 'team', p.rank, p.score, p.status FROM history_places p
        JOIN history_members m USING(place_id) WHERE p.history_id = ? AND m.wg_id IS NOT NULL AND p.status <> 'disputed'""",
                      (history_id,)).fetchall()


def competition_of(db, family, year):
    """The profiles also have the World Championships of acrobatic gymnastics, without any of our disciplines."""
    found = db.execute("""SELECT competition_id FROM competitions c WHERE family = ? AND year = ? AND level = 'senior' AND EXISTS
        (SELECT 1 FROM results r WHERE r.competition_id = c.competition_id AND r.discipline IS NOT NULL)""", (family, year)).fetchall()
    assert len(found) == 1, f'{len(found)} competitions of the profiles for {family} {year}'
    return found[0][0]


def create_competition(db, family, year, city):
    competition_id = db.execute('SELECT MAX(competition_id) + 1 FROM competitions').fetchone()[0]
    db.execute("INSERT INTO competitions(competition_id, family, year, name, level) VALUES (?, ?, ?, ?, 'senior')",
               (competition_id, COUNTS_AS[family], year, f'{family} {year} {city.upper()}'))
    return competition_id


def save_result(db, wg_id, competition_id, discipline, gender, is_team, place):
    """A result of the official profile is completed only where it has no final place."""
    if discipline == 'ALL':
        category, discipline, gender = ALL_AROUND, None, None   # as in the official profiles
    else:
        category = f'{gender} {TEAMS[discipline] if is_team else EVENTS[discipline]}'
    key = (wg_id, competition_id, category)
    official = db.execute('SELECT rank_final FROM results WHERE wg_id = ? AND competition_id = ? AND category = ?', key).fetchone()
    if official is None:
        db.execute("""INSERT INTO results(wg_id, competition_id, category, discipline, gender, is_team, is_olympic_event,
            rank_final, score_final, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                   (*key, discipline, gender, is_team, int(discipline == 'TRA' and not is_team), *place))
    elif official[0] is None:
        db.execute('UPDATE results SET rank_final = ?, score_final = ?, status = ? WHERE wg_id = ? AND competition_id = ? AND category = ?',
                   (*place, *key))


def save_world_cup_titles(db):
    """Champions of the circuit until 2008. Runs after the second profiles are joined."""
    db.execute('CREATE TABLE world_cup_titles(wg_id INTEGER, year INTEGER, category TEXT, status TEXT, PRIMARY KEY(wg_id, year, category))')
    winners = db.execute('''SELECT m.wg_id, c.year, p.gender, p.discipline, p.status FROM history_members m
        JOIN history_places p USING(place_id) JOIN history_competitions c USING(history_id)
        WHERE c.family = 'World Cup Final' AND p.rank = 1 AND m.wg_id IS NOT NULL
        AND p.status <> 'disputed' ''').fetchall()
    db.executemany('INSERT INTO world_cup_titles VALUES (?, ?, ?, ?)',
                   [(wg_id, year, f'{gender} {EVENTS[discipline]}', status) for wg_id, year, gender, discipline, status in winners])
