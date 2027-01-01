"""The All-Europe Teams of a season: five athletes per team for women and five for men, in each discipline (owner, 1 January 2027).

The teams will be chosen by vote and who votes is still to be decided. Until then the names are the best Europeans of the power
ranking, in its order: the base for the nominees, never the result. In synchronised each place belongs to a pair.
The season, the teams and the events are in database/rules/all_europe.json. Writes site/data/all_europe.json.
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


def place_of(db, category, row):
    members, _, country, points = row
    return {'athletes': athletes_of(db, members), 'country': country, 'points': points,
            'honours': honours(finals(db, RULES['season'], category, members))}


def team(db, ranking, position):
    """The first team takes the first places of the ranking of each event, the second team the next ones."""
    size = RULES['athletes_per_team']
    chosen = slice(position * size, (position + 1) * size)
    return [{'code': discipline['code'], 'name': discipline['name'],
             'events': [{'gender': gender, 'places': [place_of(db, category, row) for row in ranking[category][chosen]]}
                        for gender, category in discipline['events'].items()]}
            for discipline in RULES['disciplines']]


def collect(db):
    ranking = power_ranking.season(db, RULES['season'], common.european_federations())
    return [{'name': name, 'disciplines': team(db, ranking, position)} for position, name in enumerate(RULES['teams'])]


def build():
    db = common.database()
    content = {'season': RULES['season'], 'coverage': COVERAGE, 'estimated': False, 'teams': collect(db)}
    db.close()
    return common.write_site_data('all_europe.json', content)
