"""Athletes of the federations outside Europe: a list for the search and one file for each athlete.

The site opens with the European athletes (site/data/athletes.js). The list written here is only downloaded when somebody searches or opens
an athlete from elsewhere, and the results of an athlete only when that athlete is opened, so no page gets heavier.
Writes site/data/world/index.json and site/data/world_athletes/<wg_id>.json.
"""
import re
from collections import defaultdict

from stats import athlete_extras, common

INDEX = 'world/index.json'
FOLDER = 'world_athletes'
LEADERS_SHOWN = 8       # the row of athletes under the page of one athlete
BEST_RESULTS_SHOWN = 5
ORDER = common.rule_json('medal_order.json')
FAMILIES = {'Olympic Games': 'OG', 'The World Games': 'WG', 'World Championships': 'W', 'Multisport Events / Games': 'G',
            'Continental Games': 'G'}
EXTRAS = {'EF': 'completed_routines', 'WS': 'series_titles', 'QT': 'left_out', 'RF': 'form'}
MAIN_DISCIPLINE = {'TRA': 'TRA', 'SYN': 'TRA', 'DMT': 'DMT', 'TUM': 'TUM'}
WEIGHT_OF_A_SENIOR_RESULT = 3   # to tell the main discipline, as the athlete page does


def results_by_athlete(db):
    """Every result, the oldest competition first."""
    found = defaultdict(list)
    for row in db.execute("""SELECT r.*, c.family, c.level, c.year, c.name FROM results r JOIN competitions c USING (competition_id)
            ORDER BY c.year, r.competition_id, r.category"""):
        # a few athletes also have results in other gymnastics disciplines
        if row['discipline'] or row['category'] == 'Team All-Around':
            found[row['wg_id']].append(row)
    return found


def competition_code(row):
    """The place of the competition in the order decided by the owner (`medal_order.json`)."""
    family, olympic = row['family'], bool(row['is_olympic_event'])
    if family == 'Continental Championships':
        if 'europe' not in row['name'].lower():
            return 'C'
        return 'E1' if olympic and row['rank_final'] == 1 else 'E'
    if family == 'World Cup qualifying for OG':
        return 'OQ' if olympic else 'WC'
    return FAMILIES.get(family) or ('WC' if re.search('World.*Cup', family) else '')


def importance(row):
    """The smaller, the more important."""
    order = ORDER['olympic_event' if row['is_olympic_event'] else 'other_events']
    code = competition_code(row)
    return order.index(code) if code in order else len(order)


def main_discipline(rows):
    weight = dict.fromkeys(('TRA', 'DMT', 'TUM'), 0)
    for row in rows:
        if row['discipline'] in MAIN_DISCIPLINE:
            weight[MAIN_DISCIPLINE[row['discipline']]] += WEIGHT_OF_A_SENIOR_RESULT if row['level'] == 'senior' else 1
    return max(weight, key=weight.get)


def own_finals(rows, discipline):
    """Senior finals in the individual event of the discipline, the ones that put the athletes in order."""
    return [row for row in rows if row['level'] == 'senior' and row['rank_final'] and row['discipline'] == discipline
            and (row['is_olympic_event'] if discipline == 'TRA' else True)]


def medal_key(finals):
    """One count for each competition and medal, from the most important, then the number of finals."""
    places = len(ORDER['olympic_event']) + 1
    medals = [0] * (3 * places)
    for row in finals:
        if row['rank_final'] <= 3:
            medals[importance(row) * 3 + int(row['rank_final']) - 1] += 1
    return [-count for count in medals] + [-len(finals)]


def leaders(athletes, results):
    """{'TRA-male-active': wg_ids}: the best of the whole world, Europe included."""
    groups = defaultdict(list)
    for wg_id in sorted(results):
        athlete = athletes[wg_id]
        for discipline in ('TRA', 'DMT', 'TUM'):
            finals = own_finals(results[wg_id], discipline)
            if finals:
                status = 'retired' if athlete['status'] == 'retired' else 'active'
                groups[f"{discipline}-{athlete['gender']}-{status}"].append((medal_key(finals), wg_id))
    return {group: [wg_id for _, wg_id in sorted(found)[:LEADERS_SHOWN]] for group, found in sorted(groups.items())}


def best_results(rows):
    """The best places of a career in finals: medals first, the Olympic event before the others, then the importance of the competition."""
    finals = [row for row in rows if row['level'] == 'senior' and row['rank_final']]
    finals.sort(key=lambda row: (row['rank_final'] > 3, not row['is_olympic_event'], importance(row), row['rank_final'], -row['year']))
    return [{'place': int(row['rank_final']), 'event': row['category'], 'year': row['year'],
             'competition': athlete_extras.short_name(row['name'])} for row in finals[:BEST_RESULTS_SHOWN]]


def number(value):
    return None if value is None else round(float(value), 2)


def one_result(row):
    return {'competition_id': row['competition_id'], 'category': row['category'],
            'final': row['rank_final'] and int(row['rank_final']), 'final_score': number(row['score_final']),
            'qualification': row['rank_qualif'] and int(row['rank_qualif']), 'qualification_score': number(row['score_qualif'])} \
        | ({'one_source': True} if row['status'] == 'one_source' else {})


def listed(row, results):
    """One line of the search. first: how many letters of the name are the first name."""
    entry = {'id': row['wg_id'], 'name': common.display_name(row), 'first': len(row['firstname'] or ''), 'country': row['country_code'],
             'gender': 'W' if row['gender'] == 'female' else 'M', 'results': len(results)}
    if row['year_of_birth']:
        entry['born'] = int(row['year_of_birth'])
    if row['status'] == 'retired':
        entry['retired'] = 1
    return entry


def collect(db):
    europe = common.european_federations()
    athletes = {row['wg_id']: row for row in db.execute('SELECT * FROM athletes ORDER BY wg_id')}
    results = results_by_athlete(db)
    extras = athlete_extras.collect(db)
    world = [wg_id for wg_id, row in athletes.items() if row['country_code'] not in europe and results.get(wg_id)]
    index = {'athletes': [listed(athletes[wg_id], results[wg_id]) for wg_id in world], 'leaders': leaders(athletes, results)}
    files = {}
    for wg_id in world:
        own = {name: extras[key][wg_id] for key, name in EXTRAS.items() if wg_id in extras[key]}
        files[wg_id] = {'best_results': best_results(results[wg_id]), 'results': [one_result(row) for row in results[wg_id]]} | own
    return index, files


def build():
    index, files = collect(common.database())
    for old in (common.SITE_DATA / FOLDER).glob('*.json'):
        old.unlink()
    for wg_id, content in files.items():
        common.write_site_data(f'{FOLDER}/{wg_id}.json', content)
    return common.write_site_data(INDEX, index), f'site/data/{FOLDER}/ {len(files)} files'
