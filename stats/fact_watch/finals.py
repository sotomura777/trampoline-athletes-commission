"""Every place in a final of the great competitions, since 1964, in one list: what the facts about titles and medals are counted from.

For each event of each competition the first of these that has its winner: the official results (where the robot puts the new ones), the
published lists, the result books. An athlete is a wg_id or, without a profile, a name as in stats/old_champions.py.
"""
from collections import namedtuple

from stats import common
from stats.old_champions import known_as

OLYMPICS, WORLDS, EUROPEANS, WORLD_CUPS, WORLD_GAMES = 'olympics', 'worlds', 'europeans', 'world_cups', 'world_games'
OTHERS = 'others'   # Asian Games, Pan American Championships...
LISTED = {'World Championships': WORLDS, 'European Championships': EUROPEANS, 'The World Games': WORLD_GAMES}
IN_BOOKS = {'European Championships': EUROPEANS, 'Olympic Games': OLYMPICS}
KINDS = {'Individual': ('TRA', 'individual'), 'Synchro': ('SYN', 'pair'), 'Double-Mini': ('DMT', 'individual'),
         'Tumbling': ('TUM', 'individual'), 'Team Trampoline': ('TRA', 'team'), 'Team Double-Mini': ('DMT', 'team'),
         'Team Tumbling': ('TUM', 'team')}
ALL_AROUND = 'Team All-Around'
NEUTRAL = ('AIN', 'RGF', 'ROC')   # a medal without a flag is of the country of the athlete

Final = namedtuple('Final', 'family year start competition discipline gender kind rank qualification score country members')


def family_of(event):
    if 'World Games' in event:
        return WORLD_GAMES
    if common.is_regional(event) or any(word in event for word in common.MAJOR['never']):
        return None
    return common.major_kind(event) or OTHERS


def event_of(category):
    """'Men Team Tumbling' -> ('TUM', 'Men', 'team')."""
    if ALL_AROUND in category:
        return 'ALL', 'Mixed', 'team'
    gender, _, name = category.partition(' ')
    discipline, kind = KINDS.get(name, (None, None))
    return discipline, gender, kind


class Names:
    """Who is who: the number of an athlete with a profile, or the name of the others."""

    def __init__(self, db):
        rows = db.execute('SELECT wg_id, firstname, lastname, country_code, year_of_birth FROM athletes').fetchall()
        self.names = {str(row['wg_id']): common.display_name(row) for row in rows}
        self.countries = {str(row['wg_id']): row['country_code'] for row in rows}
        self.born = {str(row['wg_id']): int(row['year_of_birth']) for row in rows if row['year_of_birth']}

    def name(self, member):
        return self.names.get(member, member)

    def label(self, who):
        return ' and '.join(self.name(member) for member in who.split('|'))

    def country(self, printed, members):
        if printed in NEUTRAL and members:
            return self.countries.get(members[0], printed)
        return printed


def in_official_results(db, names):
    small = common.small_competitions(db)
    for row in db.execute("SELECT * FROM event_results WHERE level = 'senior' ORDER BY start, event_id"):
        if (row['event'], row['city']) in small:
            continue
        family, (discipline, gender, kind) = family_of(row['event']), event_of(row['category'])
        if family and discipline and (row['rank_qualif'] or row['rank_final'] or row['rank_semifinal']):   # not the reserves
            members = tuple(str(row['wg_ids']).split('|')) if row['wg_ids'] else (row['gymnasts'],)
            yield Final(family, row['year'], row['start'], str(row['event_id']), discipline, gender, kind, whole(row['rank_final']),
                        whole(row['rank_qualif']), row['score_final'], names.country(row['country'], members), members)


def in_lists(db, names):
    members = {}
    for row in db.execute('SELECT * FROM history_members ORDER BY place_id, position'):
        members.setdefault(row['place_id'], []).append(str(row['wg_id'] or known_as(row['name'])))
    for row in db.execute("SELECT * FROM history_places JOIN history_competitions USING (history_id) WHERE status <> 'disputed'"):
        if row['family'] in LISTED:
            own = tuple(members.get(row['place_id'], ()))
            kind = 'team' if row['discipline'] == 'ALL' else row['kind']
            yield Final(LISTED[row['family']], row['year'], row['date'] or str(row['year']), row['history_id'], row['discipline'],
                        row['gender'], kind, whole(row['rank']), None, row['score'], names.country(row['country'], own), own)


def in_books(db, names):
    found = db.execute(f"""SELECT DISTINCT event_type, event_id, year, date, discipline, gender, country, rank, athlete, wg_id
        FROM exercises WHERE event_type IN ({','.join('?' * len(IN_BOOKS))}) AND level = 'senior' AND phase IN ('final', 'all exercises')
        AND entry <> 'team member' AND CAST(rank AS INTEGER) > 0 ORDER BY date""", tuple(IN_BOOKS))
    for row in found:
        ids = (row['wg_id'] or '').split('|')
        printed = [known_as(name) for name in row['athlete'].split(' / ')]
        members = tuple((ids[at] if at < len(ids) else '') or name for at, name in enumerate(printed))
        kind = 'pair' if row['discipline'] == 'SYN' else 'individual'
        yield Final(IN_BOOKS[row['event_type']], row['year'], row['date'], row['event_id'], row['discipline'], row['gender'], kind,
                    int(row['rank']), None, None, names.country(row['country'], members), members)


def whole(number):
    return None if number is None else int(number)


def event_key(final):
    """World Cups are several in a year, and so were the Europeans of 2021: the day tells them apart."""
    when = final.start if final.family in (WORLD_CUPS, OTHERS) else final.year
    return final.family, when, final.discipline, final.gender, final.kind


def collect(db, names):
    """The senior entries of every event that has a winner, the oldest first."""
    chosen = {}
    for final in in_lists(db, names):
        if final.discipline == 'ALL':   # the official results also name the reserves, who have no medal
            chosen.setdefault(event_key(final), []).append(final)
    for source in (in_official_results, in_lists, in_books):
        events = {}
        for final in source(db, names):
            events.setdefault(event_key(final), []).append(final)
        for key, entries in events.items():
            if key not in chosen and any(final.rank == 1 for final in entries):
                chosen[key] = entries
    found = [final for entries in chosen.values() for final in entries]
    return sorted(found, key=lambda final: (final.year, final.start, final.rank or 999))
