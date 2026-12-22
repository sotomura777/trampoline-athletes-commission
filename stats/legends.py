"""The legends: retired athletes with a senior medal, by discipline and then women and men. In synchronised, the legend is the pair.

They are in the order of the most important medals (database/rules/medal_order.json), then of the number of finals.
Europe and the whole world are two lists with the same rules. Writes site/data/legends.json.
"""
from collections import defaultdict

from stats import common
from stats.world_athletes import medal_key, results_by_athlete

MEDALS = ('gold', 'silver', 'bronze')
DISCIPLINES = ('TRA', 'SYN', 'DMT', 'TUM')
GENDERS = {'female': 'Women', 'male': 'Men'}
COVERAGE = ('Senior medals in the results we hold: Olympic Games since 2000, World Championships since 1988, World Games since 1989, '
            'European Championships since 1987, World Cups since 2014 and World Cup Finals from 1993 to 2008.')


def count_medals(rows):
    places = [row['rank_final'] for row in rows]
    return {medal: places.count(place) for place, medal in enumerate(MEDALS, 1)}


def career(rows):
    years = [row['year'] for row in rows]
    return {'from': min(years), 'to': max(years), 'finals': len(rows), **count_medals(rows)}


def person(athlete):
    first = athlete['firstname'] or ''
    return {'wg_id': athlete['wg_id'], 'first': first, 'last': common.display_name(athlete)[len(first):].strip()}


def has_medal(rows):
    return any(row['rank_final'] <= 3 for row in rows)


def senior_finals(results):
    return {wg_id: [row for row in rows if row['level'] == 'senior' and row['rank_final']] for wg_id, rows in results.items()}


def single_athletes(athletes, finals):
    """(discipline, gender, order, card). In trampoline only the individual event counts: the teams are shown apart."""
    for wg_id, rows in finals.items():
        athlete = athletes[wg_id]
        for discipline in ('TRA', 'DMT', 'TUM'):
            own = [row for row in rows if row['discipline'] == discipline and (discipline != 'TRA' or row['is_olympic_event'])]
            if not has_medal(own):
                continue
            card = {'athletes': [person(athlete)], 'country': athlete['country_code'], **career(own)}
            teams = [row for row in rows if discipline == 'TRA' == row['discipline'] and not row['is_olympic_event']]
            if has_medal(teams):
                card['teams'] = count_medals(teams)
            yield discipline, GENDERS[athlete['gender']], (medal_key(own), wg_id), card


def pairs(athletes, finals):
    """Partners are found by the same competition, event, country, place and score."""
    together = defaultdict(list)
    for wg_id, rows in finals.items():
        for row in rows:
            if row['discipline'] == 'SYN':
                key = row['competition_id'], row['category'], athletes[wg_id]['country_code'], row['rank_final'], row['score_final']
                together[key].append((wg_id, row))
    careers = defaultdict(list)
    for found in together.values():
        if len(found) == 2:
            (one, row), (other, _) = sorted(found, key=lambda member: member[0])
            careers[one, other, row['gender']].append(row)
    for (one, other, gender), rows in careers.items():
        if has_medal(rows):
            card = {'athletes': [person(athletes[one]), person(athletes[other])], 'country': athletes[one]['country_code'], **career(rows)}
            yield 'SYN', gender, (medal_key(rows), one, other), card


def best_of(athletes, finals, shown):
    groups = {discipline: defaultdict(list) for discipline in DISCIPLINES}
    for discipline, gender, order, card in (*single_athletes(athletes, finals), *pairs(athletes, finals)):
        groups[discipline][gender].append((order, card))
    return {discipline: {gender: [card for _, card in sorted(cards[gender], key=lambda one: one[0])[:shown]] for gender in sorted(cards)}
            for discipline, cards in groups.items()}


def collect(db):
    shown = common.rule_json('legends.json')['shown']
    europe = common.european_federations()
    retired = {row['wg_id']: row for row in db.execute("SELECT * FROM athletes WHERE status = 'retired'")}
    finals = {wg_id: rows for wg_id, rows in senior_finals(results_by_athlete(db)).items() if wg_id in retired}
    of_europe = {wg_id: rows for wg_id, rows in finals.items() if retired[wg_id]['country_code'] in europe}
    return {'europe': best_of(retired, of_europe, shown), 'world': best_of(retired, finals, shown)}


def build():
    db = common.database()
    content = {'coverage': COVERAGE, 'estimated': False, **collect(db)}
    db.close()
    return common.write_site_data('legends.json', content)
