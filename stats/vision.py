"""The numbers behind the written page of the vision (/vision/in-writing). Writes site/data/vision.json.

`worlds`: individual trampoline at the first World Championships (database/rules/vision.json, from the researched timeline) and at the
latest one we hold. `after_games`: how many of the athletes of the last Olympic Games have competed again, and how many were at the
first World Championships after them. `parks` and `training`: from outside sources, kept with their address in the rules.
`rule_changes` and `triples`: chosen in the rules from the researched timeline and facts. `season`: the major
senior competitions of the last season that is over, and how many countries had one.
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


def after_games(db):
    """Individual trampoline: who was at the last Games and has a result in a senior competition that started later."""
    games = db.execute("""SELECT event_id, year, city, MAX(date) AS date FROM exercises WHERE event_type = 'Olympic Games'
        AND date = (SELECT MAX(date) FROM exercises WHERE event_type = 'Olympic Games')""").fetchone()
    athletes = {row['wg_id'] for row in db.execute('SELECT wg_id FROM exercises WHERE event_id = ?', (games['event_id'],))}
    later = [row for row in db.execute("""SELECT wg_id, event_id, event_type, year, city, date FROM exercises
        WHERE date > ? AND level = 'senior' AND discipline = 'TRA' ORDER BY date""", (games['date'],)) if row['wg_id'] in athletes]
    worlds = next(row for row in later if row['event_type'] == 'World Championships')
    at_worlds = {row['wg_id'] for row in later if row['event_id'] == worlds['event_id']}
    return {'year': games['year'], 'city': games['city'].title(), 'athletes': len(athletes), 'back': len({row['wg_id'] for row in later}),
            'worlds_year': worlds['year'], 'worlds_city': worlds['city'].title(), 'at_worlds': len(at_worlds)}


def last_season(calendar):
    """The season before the one of the next competition: it is over, so its number no longer changes."""
    before = int(calendar['to_come'][0]['start'][:4]) if calendar['to_come'] else calendar['seasons'][0]['year'] + 1
    season = next(one for one in calendar['seasons'] if one['year'] < before)
    seniors = next(group for group in season['groups'] if group['name'] == 'Seniors')['competitions']
    major = [one for one in seniors if not one['smaller']]
    return {'year': season['year'], 'competitions': len(major), 'countries': len({one['country'] for one in major})}


def build():
    rules = common.rule_json('vision.json')
    first, parks = rules['first_worlds'], rules['trampoline_parks']
    calendar = json.loads((common.SITE_DATA / 'calendar.json').read_text(encoding='utf-8'))
    db = common.database()
    content = {
        'worlds': {'first': {key: first[key] for key in ('year', 'city', 'athletes', 'countries')}, 'latest': latest_worlds(db)},
        'after_games': after_games(db),
        'parks': {key: parks[key] for key in ('first_year', 'first_parks', 'latest_year', 'latest_parks', 'jumpers_in_millions')},
        'training': {'hours_on_trampoline': rules['training']['hours_on_trampoline']},
        'rule_changes': [{'year': int(one['date'][:4]), 'short': one['short']} for one in rules['rule_changes']['changes']],
        'triples': [{'year': year, 'triples': count} for year, count in rules['triples']['steps']],
        'season': last_season(calendar),
    }
    db.close()
    return common.write_site_data('vision.json', content)
