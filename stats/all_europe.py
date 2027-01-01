"""The nominees of the All-Europe Teams of a season, for the vote of /awards (owner, 1 January 2027).

Each team has five athletes for women and five for men, in each discipline, chosen by vote: anybody votes, without an account.
The nominees are the best Europeans of the power ranking, in its order. In synchronised each nominee is a pair. The votes are
counted by worker/awards.js. Season, number of nominees and days of the vote: database/rules/all_europe.json.
Writes site/data/all_europe.json.
"""
from stats import common, power_ranking
from stats.legends import person

RULES = common.rule_json('all_europe.json')
COVERAGE = ('Nominees: senior major competitions of the season, with the points of the power ranking: World Championships, '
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


def nominee(db, category, row):
    members, _, country, points = row
    return {'id': members.replace('|', '-'), 'athletes': athletes_of(db, members), 'country': country, 'points': points,
            'honours': honours(finals(db, RULES['season'], category, members))}


def best_of(ranking):
    """The first of the ranking. Who has the same points as the last nominee is a nominee too."""
    limit = RULES['nominees_per_event']
    last = ranking[:limit][-1][3]
    return [row for row in ranking if row[3] >= last]


def collect(db):
    ranking = power_ranking.season(db, RULES['season'], common.european_federations())
    return [{'code': discipline['code'], 'name': discipline['name'],
             'events': [{'id': category, 'gender': gender, 'nominees': [nominee(db, category, row) for row in best_of(ranking[category])]}
                        for gender, category in discipline['events'].items()]}
            for discipline in RULES['disciplines']]


def build():
    db = common.database()
    content = {'season': RULES['season'], 'coverage': COVERAGE, 'estimated': False, 'voting': RULES['voting'],
               'teams': RULES['teams'], 'athletes_per_team': RULES['athletes_per_team'], 'disciplines': collect(db)}
    db.close()
    return common.write_site_data('all_europe.json', content)
