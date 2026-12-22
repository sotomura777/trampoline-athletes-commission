"""The history, the records and the reference athletes of the pages of each apparatus (/tra, /dmt, /tum).

The milestones shown are chosen in database/rules/apparatus_pages.json, each one tied to a line of the researched timeline. The records
are of the whole world, any phase of a major senior competition, under the rules in use for that mark. Runs after stats/legends.py and
writes site/data/apparatus.json, which the build puts into the pages: nothing more to download.
"""
import json
from collections import defaultdict

from database.record_periods import in_words, period_of
from stats import common, old_champions
from stats.personal_bests import performances, short_name
from stats.world_athletes import results_by_athlete

DISCIPLINES = ('TRA', 'DMT', 'TUM')
GENDERS = ('Women', 'Men')
WORLDS = 'World Championships'
DECIMALS = {'total': 2, 'difficulty': 1, 'execution': 1}


def world_champions(db):
    """{(discipline, gender): {champion: [their titles]}}. Shared titles count for each.
    A champion is a wg_id or, without a profile, a name."""
    today = dict(db.execute('SELECT wg_id, country_code FROM athletes').fetchall())
    champions = defaultdict(lambda: defaultdict(list))
    for wg_id, rows in results_by_athlete(db).items():
        for row in rows:
            if row['level'] == 'senior' and row['family'] == WORLDS and not row['is_team'] and row['rank_final'] == 1:
                champions[row['discipline'], row['gender']][wg_id].append(
                    {'wg_id': wg_id, 'name': None, 'country': today[wg_id], 'year': row['year']})
    for (discipline, gender, members), rows in old_champions.finals(db).items():
        titles = [row for row in rows if row['family'] == WORLDS and row['rank_final'] == 1]
        if titles and discipline in DISCIPLINES:
            name = members[0][1]
            champions[discipline, gender][name] += [{'wg_id': None, 'name': name, 'country': row['country'], 'year': row['year']}
                                                    for row in titles]
    return champions


def person(row, people):
    known = people.get(row['wg_id'])
    return {'wg_id': row['wg_id'] if known else None, 'name': known or row['name'], 'country': row['country']}


def most_titles(champions, people):
    most = max(map(len, champions.values()))
    holders = [person(max(titles, key=lambda title: title['year']), people) for titles in champions.values() if len(titles) == most]
    return {'value': most, 'holders': holders}


def best_mark(rows, mark, discipline, gender, people):
    """The highest mark under the rules in use, and who has it: the first to reach it comes first."""
    latest = max(row['year'] for row in rows)
    rules = period_of(discipline, gender, mark, latest)
    measured = [row for row in rows if common.can_be_a_record(row, mark) and (row['discipline'], row['gender']) == (discipline, gender)
                and period_of(discipline, gender, mark, row['year']) == rules]
    value = max(row[mark] for row in measured)
    holders = {}
    for row in measured:
        if row[mark] == value:
            place = {'event': short_name(row['event'], row['year']), 'year': row['year']}
            holders.setdefault(row['wg_id'], person(row | {'name': None}, people) | place)
    return {'value': f'{value:.{DECIMALS[mark]}f}', 'rules': in_words(rules), 'holders': list(holders.values())}


def major_routines(db):
    """Senior routines of the major competitions that are not the old compulsory one."""
    return [row for row in performances(db) if not row['compulsory'] and not row['small'] and not common.is_regional(row['event'])]


def reference_athletes(discipline, how_many):
    """The first legends with a page of their own, women and men."""
    legends = json.loads((common.SITE_DATA / 'legends.json').read_text(encoding='utf-8'))['disciplines'][discipline]
    found = []
    for gender in GENDERS:
        for card in [card for card in legends[gender] if card['athletes'][0]['wg_id']][:how_many]:
            athlete = card['athletes'][0]
            found.append({'wg_id': athlete['wg_id'], 'name': f"{athlete['first']} {athlete['last']}",
                          'country': card['country'], 'from': card['from'], 'to': card['to']})
    return found


def build():
    rules = common.rule_json('apparatus_pages.json')
    db = common.database()
    pages = common.athletes_with_page(db)
    people = {row['wg_id']: common.display_name(row) for row in db.execute('SELECT * FROM athletes') if row['wg_id'] in pages}
    rows = major_routines(db)
    champions = world_champions(db)
    content = {}
    for discipline in DISCIPLINES:
        records = [{'name': name} | {gender: best_mark(rows, mark, discipline, gender, people) for gender in GENDERS}
                   for mark, name in rules['marks'].items()]
        first = min(title['year'] for gender in GENDERS for titles in champions[discipline, gender].values() for title in titles)
        records.append({'name': 'Most world titles', 'first': first}
                       | {gender: most_titles(champions[discipline, gender], people) for gender in GENDERS})
        content[discipline] = {
            'milestones': [{key: milestone[key] for key in ('year', 'title', 'text')} for milestone in rules['milestones'][discipline]],
            'records': records,
            'athletes': reference_athletes(discipline, rules['athletes_shown_per_gender']),
        }
    db.close()
    content['lowest_difficulty'] = common.FULL_ROUTINE['lowest_difficulty']
    return common.write_site_data('apparatus.json', content)
