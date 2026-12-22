"""Old results that only one source gives. They are shown with a warning (decided by the owner on 22 December 2026)."""
from collections import defaultdict

from stats import common

MARKED = '''SELECT r.wg_id, r.competition_id, r.category, a.country_code FROM results r JOIN athletes a USING(wg_id)
    WHERE r.status = 'one_source' ORDER BY r.wg_id, r.competition_id, r.category'''


def collect(db, europe):
    found = defaultdict(list)
    for row in db.execute(MARKED):
        if row['country_code'] in europe:
            found[row['wg_id']].append({'competition_id': row['competition_id'], 'category': row['category']})
    return found


def build():
    db = common.database()
    content = {'coverage': 'World Cup Finals from 1993 to 2000. World Championships and World Games are still being checked.',
               'estimated': False, 'athletes': collect(db, common.european_federations())}
    db.close()
    return common.write_site_data('one_source.json', content)
