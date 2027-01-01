"""The legends: retired athletes with a senior medal, by discipline and then women and men. In synchronised, the legend is the pair.

They are in the order of the most important medals (database/rules/medal_order.json), then of the number of finals.
The athletes of before 1995 without an official profile count too (stats/old_champions.py). Writes site/data/legends.json.
"""
from collections import defaultdict

from stats import common, old_champions
from stats.world_athletes import medal_key, results_by_athlete

RULES = common.rule_json('legends.json')
MEDALS = ('gold', 'silver', 'bronze')
DISCIPLINES = ('TRA', 'SYN', 'DMT', 'TUM')
GENDERS = {'female': 'Women', 'male': 'Men'}
COVERAGE = ('Senior medals in the results we hold: Olympic Games since 2000, World Championships since 1964, World Games since 1981, '
            'European Championships since 1969, World Cups since 1993.')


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


def is_individual(row):
    return bool(row['is_olympic_event']) if row['discipline'] == 'TRA' else not row['is_team']


def single_athletes(athletes, finals):
    """(discipline, gender, order, card). Only the individual event counts: the medals of the teams are shown apart."""
    for wg_id, rows in finals.items():
        athlete = athletes[wg_id]
        for discipline in ('TRA', 'DMT', 'TUM'):
            events = [row for row in rows if row['discipline'] == discipline]
            own = [row for row in events if is_individual(row)]
            if not has_medal(own):
                continue
            card = {'athletes': [person(athlete)], 'country': athlete['country_code'], **career(own)}
            teams = [row for row in events if not is_individual(row)]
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


def member(wg_id, name, athletes):
    """An athlete of an old list. The page of the athlete only exists with a profile."""
    if wg_id in athletes:
        return person(athletes[wg_id])
    first, _, last = name.partition(' ')
    return {'wg_id': None, 'first': first, 'last': last}


def without_profile(db, athletes):
    """The country is the one of the last final: the Soviet Union for most of the Soviet champions."""
    for (discipline, gender, members), rows in old_champions.finals(db).items():
        if has_medal(rows):
            card = {'athletes': [member(wg_id, name, athletes) for wg_id, name in members], 'country': rows[-1]['country'], **career(rows)}
            yield discipline, gender, (medal_key(rows), *(name for _, name in members)), card


def best_of(cards, listed):
    groups = {discipline: defaultdict(list) for discipline in DISCIPLINES}
    for discipline, gender, (medals, *names), card in cards:
        groups[discipline][gender].append((medals, [str(name) for name in names], card))
    return {discipline: {gender: [card for *_, card in sorted(found[gender], key=lambda one: one[:2])[:listed]] for gender in sorted(found)}
            for discipline, found in groups.items()}


def collect(db):
    retired = {row['wg_id']: row for row in db.execute("SELECT * FROM athletes WHERE status = 'retired'")}
    finals = {wg_id: rows for wg_id, rows in senior_finals(results_by_athlete(db)).items() if wg_id in retired}
    cards = (*single_athletes(retired, finals), *pairs(retired, finals), *without_profile(db, retired))
    return best_of(cards, RULES['listed'])


def build():
    db = common.database()
    content = {'coverage': COVERAGE, 'estimated': False, 'shown_first': RULES['shown_first'], 'disciplines': collect(db)}
    db.close()
    return common.write_site_data('legends.json', content)
