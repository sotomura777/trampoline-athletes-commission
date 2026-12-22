"""How many senior seasons each athlete has: the years with at least one major senior competition.

Decided by the owner on 22 December 2026: a year without one does not count, even between two years that do.
Junior, regional and smaller competitions and test events make no season (`senior_seasons.json`). An entry with no place and no score is
somebody who did not compete. Writes site/data/senior_seasons.json, with the athletes of the whole world.
"""
from collections import defaultdict

from stats import common

RULE = common.rule_json('senior_seasons.json')
COVERAGE = 'World Championships since 1964, World Games since 1981, World Cups since 1993, European Championships, Olympic Games and the ' \
           'championships and games of the other continents. Some of the older competitions are missing, ' \
           'so an old career can have more seasons.'


def marks(values):
    return ','.join('?' * len(values))


def in_official_results(db):
    """The results of the athlete pages. Some athletes also have results in other gymnastics disciplines, which do not count."""
    left_out = RULE['families_left_out']
    return db.execute(f"""SELECT DISTINCT r.wg_id, c.year FROM results r JOIN competitions c USING (competition_id)
        WHERE c.level = 'senior' AND c.family NOT IN ({marks(left_out)}) AND (r.discipline IS NOT NULL OR r.category = 'Team All-Around')
        AND COALESCE(r.rank_final, r.rank_qualif, r.score_final, r.score_qualif) IS NOT NULL""", left_out)


def in_result_books(db):
    """A few competitions are only in the result books. A pair has the numbers of both athletes, '123|456'."""
    left_out = RULE['event_types_left_out']
    for row in db.execute(f"""SELECT DISTINCT wg_id, year, event FROM exercises WHERE level = 'senior' AND wg_id <> ''
            AND event_type NOT IN ({marks(left_out)}) AND (rank <> '' OR score > 0)""", left_out):
        if not common.is_regional(row['event']):
            for wg_id in filter(None, row['wg_id'].split('|')):
                yield int(wg_id), row['year']


def collect(db):
    pages = common.athletes_with_page(db)
    years = defaultdict(set)
    for wg_id, year in [*in_official_results(db), *in_result_books(db)]:
        if wg_id in pages:
            years[wg_id].add(year)
    return {wg_id: {'seasons': len(own), 'first': min(own), 'last': max(own)} for wg_id, own in sorted(years.items())}


def build():
    db = common.database()
    content = {'coverage': COVERAGE, 'estimated': False, 'athletes': collect(db)}
    db.close()
    return common.write_site_data('senior_seasons.json', content)
