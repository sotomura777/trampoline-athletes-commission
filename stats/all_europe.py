"""The All-Europe Teams of a season: the best European of each event in the 1st Team, the next one in the 2nd (owner, 1 January 2027).

The order is the one of the power ranking, so the teams never disagree with it. In synchronised the place belongs to the pair.
The season, the teams and the places are in database/rules/all_europe.json. Writes site/data/all_europe.json.
"""
from stats import common, power_ranking
from stats.legends import person

RULES = common.rule_json('all_europe.json')
COVERAGE = ('Senior major competitions of the season, with the points of the power ranking: World Championships, '
            'the best three World Cups and the best continental result. Only athletes of European federations.')
PODIUM = 3


def finals(db, season, category, members):
    """[(code of the competition, place)] of the finals of an athlete or pair in the season."""
    rows = db.execute("""SELECT event, rank_final FROM event_results WHERE level = 'senior' AND year = ? AND category = ?
            AND wg_ids = ? AND rank_final IS NOT NULL""", (season, category, members))
    return [(power_ranking.competition_code(row['event']), int(row['rank_final'])) for row in rows]


def counted(number, words):
    one, many = words
    return f'{number} {one if number == 1 else many}'


def honours(places):
    """The medals of the season in words: the Worlds, the Europeans, then the World Cups together."""
    found = [names[place - 1] for code, names in RULES['honours_by_place'].items()
             for where, place in places if where == code and place <= PODIUM]
    cups = RULES['honours_in_world_cups']
    podiums = [place for code, place in places if code in cups['codes'] and place <= PODIUM]
    wins = podiums.count(1)
    if podiums and wins == len(podiums):
        found.append(counted(wins, cups['only_wins']))
    elif podiums:
        found.append(counted(len(podiums), cups['podiums']) + (f" ({counted(wins, cups['wins'])})" if wins else ''))
    return found


def athletes_of(db, members):
    return [person(db.execute('SELECT * FROM athletes WHERE wg_id = ?', (wg_id,)).fetchone()) for wg_id in members.split('|')]


def place_in(db, ranking, category, position):
    members, _, country, points = ranking[category][position]
    return {'athletes': athletes_of(db, members), 'country': country, 'points': points,
            'honours': honours(finals(db, RULES['season'], category, members))}


def collect(db):
    ranking = power_ranking.season(db, RULES['season'], common.european_federations())
    return [{'name': name, 'disciplines': [
        {'code': discipline['code'], 'name': discipline['name'],
         'places': [{'gender': gender, **place_in(db, ranking, category, position)}
                    for gender, category in discipline['places'].items()]}
        for discipline in RULES['disciplines']]} for position, name in enumerate(RULES['teams'])]


def build():
    db = common.database()
    content = {'season': RULES['season'], 'coverage': COVERAGE, 'estimated': False, 'teams': collect(db)}
    db.close()
    return common.write_site_data('all_europe.json', content)
