"""Medals of each country, and the athletes who won them.

A result counts for the country the athlete represented on that day (table `represented`), also when the athlete has another country today.
A pair or a team is one medal for its country. Writes site/data/country_medals.json (Europe),
site/data/world/country_medals.json (the other federations, downloaded when one of them is chosen) and site/data/represented.json.
"""
from collections import defaultdict

from stats import common

MEDALS = {1: 'gold', 2: 'silver', 3: 'bronze'}
RESULTS = '''SELECT r.wg_id, r.competition_id, r.category, r.discipline, r.gender, r.is_team, r.rank_final, r.status, c.family, c.level,
        p.country, a.firstname, a.lastname, a.gender AS sex, a.year_of_birth, a.country_code AS today
    FROM results r JOIN represented p USING(wg_id, competition_id, category) JOIN competitions c USING(competition_id)
    JOIN athletes a USING(wg_id) WHERE r.discipline IS NOT NULL ORDER BY r.wg_id'''


def no_medals():
    return dict.fromkeys(MEDALS.values(), 0)


class Country:
    def __init__(self):
        self.finals = 0
        self.medals = defaultdict(lambda: defaultdict(no_medals))
        self.athletes = {}
        self.one_source = 0   # medals that only one source gives
        self.counted = set()   # medals of a pair or a team already counted

    def athlete(self, row):
        if row['wg_id'] not in self.athletes:
            self.athletes[row['wg_id']] = {
                'wg_id': row['wg_id'], 'name': common.display_name(row), 'gender': 'Women' if row['sex'] == 'female' else 'Men',
                'born': int(row['year_of_birth']) if row['year_of_birth'] else None,
                'disciplines': [], 'finals': 0, **no_medals()}
        return self.athletes[row['wg_id']]

    def add(self, row, families):
        athlete = self.athlete(row)
        if row['discipline'] not in athlete['disciplines']:
            athlete['disciplines'].append(row['discipline'])
        if row['family'] not in families or row['level'] != 'senior' or not row['rank_final']:
            return
        self.finals += 1
        athlete['finals'] += 1
        medal = MEDALS.get(row['rank_final'])
        if not medal:
            return
        athlete[medal] += 1
        key = (row['competition_id'], row['category'], medal)
        if key not in self.counted:
            self.counted.add(key)
            self.one_source += row['status'] == 'one_source'
            self.medals['TEAM' if row['is_team'] else row['discipline']][row['gender']][medal] += 1

    def summary(self, athletes_shown):
        best = sorted(self.athletes.values(), key=lambda athlete: [-athlete[key] for key in (*MEDALS.values(), 'finals')])
        total = {medal: sum(genders[gender][medal] for genders in self.medals.values() for gender in genders) for medal in MEDALS.values()}
        return {'athletes': len(self.athletes), 'finals': self.finals, 'total': total, 'one_source': self.one_source,
                'medals': self.medals, 'best': best[:athletes_shown]}


def collect(db, rules, shown):
    countries = defaultdict(Country)
    for row in db.execute(RESULTS):
        if row['country'] in shown:
            countries[row['country']].add(row, rules['families'])
    names = country_names(db)
    return {code: {'name': names.get(code, code), **countries[code].summary(rules['athletes_shown'])} for code in sorted(countries)}


def country_names(db):
    """The official names, and the names of the former countries that have a page of their own."""
    rows = db.execute('''SELECT country_code, country_name FROM athletes WHERE country_name IS NOT NULL
        GROUP BY country_code, country_name ORDER BY COUNT(*)''')
    return {**dict(tuple(row) for row in rows), **former_countries()}


def former_countries():
    return {row['counts_for']: row['name'] for row in common.rule_rows('represented_country.csv') if row['name']}


def other_countries(db):
    """The results of athletes who had another country than today, for the page of the athlete."""
    found = defaultdict(list)
    for row in db.execute(RESULTS):
        if row['country'] != row['today']:
            found[row['wg_id']].append({'competition_id': row['competition_id'], 'category': row['category'], 'country': row['country']})
    return found


def build():
    db = common.database()
    rules = common.rule_json('country_medals.json')
    here = {*common.european_federations(), *former_countries()}
    elsewhere = {row['country'] for row in db.execute('SELECT DISTINCT country FROM represented')} - here
    coverage = 'Senior medals of the official athlete profiles and, before them, of the World Championships, World Games and Europeans.'
    about = {'coverage': coverage, 'estimated': False}
    europe, world = collect(db, rules, here), collect(db, rules, elsewhere)
    names = {code: country['name'] for code, country in world.items()}
    lines = [common.write_site_data('country_medals.json', {**about, 'countries': europe, 'elsewhere': names}),
             common.write_site_data('world/country_medals.json', {**about, 'countries': world}),
             common.write_site_data('represented.json', {'coverage': 'Results of athletes who represented another country than today.',
                                                         'estimated': False, 'athletes': other_countries(db)})]
    db.close()
    return ', '.join(lines)
