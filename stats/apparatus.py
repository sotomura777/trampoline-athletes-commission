"""The history, the records and the reference athletes of the pages of each apparatus (/tra, /dmt, /tum).

The milestones shown are chosen in database/rules/apparatus_pages.json, each one tied to a line of the researched timeline. The records
are of European athletes, any phase of a senior competition, under the rules in use for that mark. Runs after stats/legends.py and writes
site/data/apparatus.json, which the build puts into the pages: nothing more to download.
"""
import csv
import json
from collections import defaultdict

from database.record_periods import in_words, period_of
from stats import common
from stats.personal_bests import performances, short_name

DISCIPLINES = ('TRA', 'DMT', 'TUM')
GENDERS = ('Women', 'Men')
FACTS = common.ROOT / 'database/sources/facts'
DECIMALS = {'total': 2, 'difficulty': 1, 'execution': 1}
# The profiles have the champions since 1989, almost all; the result lists have the others, by name.
CHAMPIONS = """SELECT year, discipline, gender, wg_id, NULL AS name, country_code AS country
    FROM v_results WHERE level = 'senior' AND is_team = 0
    AND family = 'Continental Championships' AND competition LIKE '%urope%' AND rank_final = 1"""
OLDER_CHAMPIONS = """SELECT DISTINCT year, discipline, gender, CAST(NULLIF(wg_id, '') AS INTEGER) AS wg_id, athlete AS name, country
    FROM exercises WHERE event_type = 'European Championships' AND level = 'senior' AND phase IN ('final', 'all exercises')
    AND CAST(rank AS INTEGER) = 1"""


def read_facts(name):
    with (FACTS / name).open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def european_champions(db):
    """{(discipline, gender, year): {champion: row}}. Shared titles count for each. Every year has one source: the first that has it."""
    sources = [db.execute(CHAMPIONS).fetchall(), db.execute(OLDER_CHAMPIONS).fetchall(),
               [row | {'wg_id': None, 'year': int(row['year'])} for row in read_facts('european_champions_without_book.csv')]]
    champions = {}
    for rows in sources:
        found = defaultdict(dict)
        for row in rows:
            if row['discipline'] in DISCIPLINES:
                found[row['discipline'], row['gender'], row['year']][row['wg_id'] or row['name']] = row
        champions = dict(found) | champions
    return champions


def person(row, people):
    known = people.get(row['wg_id'])
    return {'wg_id': row['wg_id'] if known else None, 'name': known or row['name'], 'country': row['country']}


def most_titles(champions, discipline, gender, people):
    titles = defaultdict(list)
    for (event, who, _), winners in sorted(champions.items()):
        if (event, who) == (discipline, gender):
            for champion, row in winners.items():
                titles[champion].append(row)
    most = max(map(len, titles.values()))
    holders = [person(rows[-1], people) for rows in titles.values() if len(rows) == most]
    return {'value': most, 'holders': holders}


def best_mark(rows, mark, discipline, gender, people):
    """The highest mark under the rules in use, and who has it: the first to reach it comes first."""
    latest = max(row['year'] for row in rows)
    rules = period_of(discipline, gender, mark, latest)
    measured = [row for row in rows if row[mark] is not None and (row['discipline'], row['gender']) == (discipline, gender)
                and period_of(discipline, gender, mark, row['year']) == rules]
    value = max(row[mark] for row in measured)
    holders = {}
    for row in measured:
        if row[mark] == value:
            place = {'event': short_name(row['event'], row['year']), 'year': row['year']}
            holders.setdefault(row['wg_id'], person(row | {'name': None}, people) | place)
    return {'value': f'{value:.{DECIMALS[mark]}f}', 'rules': in_words(rules), 'holders': list(holders.values())}


def european_routines(db):
    """Senior routines that are not the old compulsory one nor a much easier one."""
    lowest = common.rule_json('full_routine.json')['lowest_difficulty']
    europe = common.european_federations()
    return [dict(row) for row in performances(db)
            if row['country'] in europe and not row['compulsory'] and (row['difficulty'] or 0) >= lowest.get(row['discipline'], 0)]


def reference_athletes(discipline, how_many):
    """The first legends of Europe, women and men."""
    legends = json.loads((common.SITE_DATA / 'legends.json').read_text(encoding='utf-8'))['europe'][discipline]
    found = []
    for gender in GENDERS:
        for card in legends[gender][:how_many]:
            athlete = card['athletes'][0]
            found.append({'wg_id': athlete['wg_id'], 'name': f"{athlete['first']} {athlete['last']}",
                          'country': card['country'], 'from': card['from'], 'to': card['to']})
    return found


def build():
    rules = common.rule_json('apparatus_pages.json')
    db = common.database()
    pages = common.athletes_with_page(db)
    people = {row['wg_id']: common.display_name(row) for row in db.execute('SELECT * FROM athletes') if row['wg_id'] in pages}
    rows = european_routines(db)
    champions = european_champions(db)
    content = {}
    for discipline in DISCIPLINES:
        records = [{'name': name} | {gender: best_mark(rows, mark, discipline, gender, people) for gender in GENDERS}
                   for mark, name in rules['marks'].items()]
        first = min(year for event, _, year in champions if event == discipline)
        records.append({'name': 'Most European titles', 'first': first}
                       | {gender: most_titles(champions, discipline, gender, people) for gender in GENDERS})
        content[discipline] = {
            'milestones': [{key: milestone[key] for key in ('year', 'title', 'text')} for milestone in rules['milestones'][discipline]],
            'records': records,
            'athletes': reference_athletes(discipline, rules['athletes_shown_per_gender']),
        }
    db.close()
    content['lowest_difficulty'] = common.rule_json('full_routine.json')['lowest_difficulty']
    return common.write_site_data('apparatus.json', content)
