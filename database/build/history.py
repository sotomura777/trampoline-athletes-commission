"""Places from before the official results database: World Championships 1964-2007, World Cup Finals 1993-2008, World Games 1981-2025.

Three tables: history_competitions, history_places (one row per athlete, pair or team that got a place) and history_members (one row per
athlete of that place). history_competitions.in_results = 1 marks the competitions that the official profiles already have.

The other World Championships and World Games are then added to `competitions` and `results` for the athletes with a profile, so every
statistic counts them without knowing where they came from. World Cup Finals and teams (printed by country only) stay in the history tables.
"""
import re
import unicodedata

import pandas as pd

from read_rules import rule_rows

FAMILIES = {'World Championships': 'World Championships', 'World Cup Final': 'World Cup Final', 'The World Games': 'The World Games'}
SETTLED = {row['printed_name']: int(row['wg_id']) for row in rule_rows('history_names.csv')}   # other spellings, read one by one
ADDED_TO_RESULTS = ('World Championships', 'The World Games')
EVENTS = {'TRA': 'Individual', 'SYN': 'Synchro', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}   # names of the official categories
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
    places['year'] = places.year.astype(int)
    places['family'] = places.event.map(FAMILIES)
    assert places.family.notna().all(), 'a competition of database/sources/history/ has no family'
    places['history_id'] = places.family.str.lower().str.replace(' ', '_') + '_' + places.year.astype(str)
    places.insert(0, 'place_id', range(1, len(places) + 1))
    return places


def members_of(place, known, later_countries):
    """Teams are printed by country only, and so are some pairs: those places have no members."""
    if place.kind == 'team' or not place.name:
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
            gender TEXT, kind TEXT, phase TEXT, rank INTEGER, country TEXT, score REAL, note TEXT, source TEXT);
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
    columns = ['place_id', 'history_id', 'discipline', 'gender', 'kind', 'phase', 'rank', 'country', 'score', 'note', 'source']
    places['rank'] = pd.to_numeric(places['rank'])
    places['score'] = pd.to_numeric(places.score.replace('', None))
    places[columns].to_sql('history_places', db, index=False, if_exists='append')
    members = [member for place in places.itertuples() for member in members_of(place, known, later_countries)]
    db.executemany('INSERT INTO history_members VALUES (?,?,?,?)', members)
    add_to_results(db)


def add_to_results(db):
    """The places of the competitions that the official profiles do not have, in the same tables as the official ones."""
    missing = db.execute(f"""SELECT history_id, family, year, city FROM history_competitions
        WHERE in_results = 0 AND family IN ({','.join('?' * len(ADDED_TO_RESULTS))}) ORDER BY year, family""", ADDED_TO_RESULTS).fetchall()
    next_id = db.execute('SELECT MAX(competition_id) + 1 FROM competitions').fetchone()[0]
    for competition_id, (history_id, family, year, city) in enumerate(missing, next_id):
        db.execute("INSERT INTO competitions(competition_id, family, year, name, level) VALUES (?, ?, ?, ?, 'senior')",
                   (competition_id, family, year, f'{family} {year} {city.upper()}'))
        places = db.execute("""SELECT m.wg_id, p.discipline, p.gender, p.rank, p.score FROM history_places p
            JOIN history_members m USING(place_id) WHERE p.history_id = ? AND m.wg_id IS NOT NULL""", (history_id,)).fetchall()
        db.executemany("""INSERT INTO results(wg_id, competition_id, category, discipline, gender, is_team, is_olympic_event,
            rank_final, score_final) VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)""",
                       [(wg_id, competition_id, f'{gender} {EVENTS[discipline]}', discipline, gender, int(discipline == 'TRA'), rank, score)
                        for wg_id, discipline, gender, rank, score in places])
