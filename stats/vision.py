"""The numbers behind the written page of the vision (/vision/in-writing). Writes site/data/vision.json.

`worlds`: individual trampoline at the first World Championships (database/rules/vision.json, from the researched timeline) and at the
latest one we hold. `season`: the major senior competitions of the last season that is over, and how many countries had one.
The build writes them into the page: nothing more to download. Runs after stats/calendar.py.
"""
import json

from stats import common
from stats.sport_numbers import GENDERS, RULES as NUMBERS, countries_of, entries


def latest_worlds(db):
    found = entries(db, NUMBERS['competitions']['worlds'])
    year = max(found['TRA', 'Women'])
    fields = [found['TRA', gender][year] for gender in GENDERS]
    city = db.execute("SELECT city FROM exercises WHERE event_type = 'World Championships' AND level = 'senior' AND year = ?", (year,))
    return {'year': year, 'city': city.fetchone()['city'].title(), 'athletes': sum(map(len, fields)),
            'countries': len(set().union(*map(countries_of, fields)))}


def last_season(calendar):
    """The season before the one of the next competition: it is over, so its number no longer changes."""
    before = int(calendar['to_come'][0]['start'][:4]) if calendar['to_come'] else calendar['seasons'][0]['year'] + 1
    season = next(one for one in calendar['seasons'] if one['year'] < before)
    seniors = next(group for group in season['groups'] if group['name'] == 'Seniors')['competitions']
    major = [one for one in seniors if not one['smaller']]
    return {'year': season['year'], 'competitions': len(major), 'countries': len({one['country'] for one in major})}


def build():
    first = common.rule_json('vision.json')['first_worlds']
    calendar = json.loads((common.SITE_DATA / 'calendar.json').read_text(encoding='utf-8'))
    db = common.database()
    content = {
        'worlds': {'first': {key: first[key] for key in ('year', 'city', 'athletes', 'countries')}, 'latest': latest_worlds(db)},
        'season': last_season(calendar),
    }
    db.close()
    return common.write_site_data('vision.json', content)
