"""The finals of the athletes who have no official profile, almost all from before 1995: Judy Wills, Brett Austine, Andrea Holmes...

The World Championships and World Games come from the published lists, the Europeans from the result books. Without a profile there is
no number to join by, so an athlete is the name and the gender. The other spellings of a name are in database/rules/old_names.csv.
Used by stats/legends.py. A row has the same fields as the results of an athlete with a profile.
"""
from collections import defaultdict

from stats import common

SAME_NAME = {row['printed']: row['name'] for row in common.rule_rows('old_names.csv')}
EVENTS = {'TRA': 'Individual', 'SYN': 'Synchro', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}
LISTS = """SELECT p.place_id, c.history_id AS competition_id, c.family, c.year, c.family AS name, p.discipline, p.gender, p.country,
        p.rank AS place, m.name AS athlete, m.wg_id
    FROM history_places p JOIN history_competitions c USING (history_id) JOIN history_members m USING (place_id)
    WHERE p.kind != 'team' AND p.status != 'disputed' AND c.family IN ('World Championships', 'The World Games')
    AND p.rank IS NOT NULL ORDER BY c.year, p.place_id, m.position"""
BOOKS = """SELECT DISTINCT event_id AS competition_id, year, discipline, gender, country, CAST(rank AS INTEGER) AS place, athlete, wg_id
    FROM exercises WHERE event_type = 'European Championships' AND level = 'senior' AND phase IN ('final', 'all exercises')
    AND CAST(rank AS INTEGER) > 0 ORDER BY year"""


def known_as(name):
    return SAME_NAME.get(name, name)


def in_lists(db):
    """One entry for each place: (row, [(wg_id or None, name)])."""
    places = defaultdict(list)
    for row in db.execute(LISTS):
        places[row['place_id']].append(row)
    return [(rows[0], [(row['wg_id'], known_as(row['athlete'])) for row in rows]) for rows in places.values()]


def in_books(db):
    found = []
    for row in db.execute(BOOKS):
        names = [known_as(name) for name in row['athlete'].split(' / ')]
        ids = [int(one) if one.isdigit() else None for one in (row['wg_id'] or '').split('|')]
        ids += [None] * (len(names) - len(ids))
        found.append((dict(row) | {'family': 'Continental Championships', 'name': 'European Championships'}, list(zip(ids, names))))
    return found


def final(row):
    """The fields that the medals and their importance need."""
    kept = {key: row[key] for key in ('competition_id', 'family', 'name', 'year', 'discipline', 'gender', 'country')}
    return kept | {'category': EVENTS[row['discipline']], 'level': 'senior', 'rank_final': row['place'],
                   'is_olympic_event': int(row['discipline'] == 'TRA')}


def finals(db):
    """{(discipline, gender, members): finals}, only where one of them has no profile. members: (wg_id or None, name) of one or of two."""
    found = defaultdict(dict)
    for row, members in in_lists(db) + in_books(db):
        expected = 2 if row['discipline'] == 'SYN' else 1
        if len(members) == expected and any(wg_id is None for wg_id, _ in members):
            key = row['discipline'], row['gender'], tuple(sorted(members, key=lambda member: member[1]))
            found[key].setdefault((row['family'], row['year']), final(row))
    return {key: list(rows.values()) for key, rows in found.items()}
