"""What the commission could not find out and asks the community, for the page /questions.

The questions are chosen in database/rules/open_questions.json. The missing sheets are not written there: they come from the lists of
competitions, so a competition leaves the page by itself when its results are found.
"""
from stats import calendar, common

COVERAGE = 'Doubts left by the research of December 2026: World Championships, Europeans, World Cups and Games since 1964.'
STAGES = 'world_cup_stages_1991-2013_coverage.csv'


def sheet(row, name, cities):
    city = cities.get(row['city'], row['city'])
    return {'id': row['event_id'], 'name': name, 'city': city, 'country': row['host'], 'year': int(row['year'])}


def without_results(rules):
    """The stages of the World Cup of which no result was found."""
    return [sheet(row, 'World Cup', rules['cities']) for row in common.read_facts(STAGES) if row['known'] == 'nothing']


def totals_only(rules):
    """The competitions with places and totals, but without difficulty, execution or time of flight."""
    rows = [row | {'host': row['country']} for row in calendar.catalogue() if row['what_we_have'].startswith('totals')]
    rows.sort(key=lambda row: row['first_day'])
    return [sheet(row, rules['names'].get(row['event_id'], 'World Cup'), rules['cities']) for row in rows]


def collect(rules):
    """A solved question stays in its list in the rules: the page shows it only among the solved ones."""
    solved = {one['id'] for one in rules['solved']}

    def still_open(questions):
        return [one for one in questions if one['id'] not in solved]

    return {
        'coverage': COVERAGE, 'estimated': False,
        'two_names': still_open(rules['two_names']),
        'without_results': still_open(without_results(rules['sheets'])),
        'totals_only': still_open(totals_only(rules['sheets'])),
        'gaps': still_open(rules['gaps']),
        'solved': rules['solved'],
    }


def open_ids(content):
    return [one['id'] for part in ('two_names', 'without_results', 'totals_only', 'gaps') for one in content[part]]


def build():
    content = collect(common.rule_json('open_questions.json'))
    return common.write_site_data('open_questions.json', content)
