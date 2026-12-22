"""Power ranking: the points of each season, by event. Europe is shown first; the world is a second list, asked for with a button.

The values are decisions of the commission: database/rules/power_ranking.json and competition_names.csv. Every place takes a share of the
value of its competition, individual events only; in synchronised a pair is ranked as a pair. Only the best World Cups and the
best continental result of the season count (`best_results_that_count`), so travelling more is not an advantage by itself. Writes
site/data/world_ranking.json; the European lists still go inside site/data/athletes.js, through generator/prototype/site_home.py.
"""
from collections import defaultdict

from stats import common

FILE = 'world_ranking.json'
RULES = common.rule_json('power_ranking.json')
OLYMPIC_EVENTS = ('Men Individual', 'Women Individual')
EVENTS = (*OLYMPIC_EVENTS, 'Men Synchro', 'Women Synchro', 'Mixed Synchro', 'Men Double-Mini', 'Women Double-Mini',
          'Men Tumbling', 'Women Tumbling')   # the multi-sport games also have the other gymnastics disciplines
NEUTRAL = 'AIN'
SHOWN = 10
CODES = (('World Championships', 'W'), ('European Championships', 'E'), ('World Cup', 'WC'), ('World Games', 'WG'),
         ('European Games', 'G'), ('Asian Games', 'G'), ('Pan American Games', 'G'), ('Olympiad', 'OG'), ('Championship', 'C'))


def competition_code(event):
    if common.is_regional(event):
        return None
    code = next((code for words, code in CODES if words in event), None)
    return 'OQ' if code == 'WC' and 'Qualifying OG' in event else code


def percent(place):
    """Share of the value of the competition: the final, then a step down for the semifinal and another for the qualification."""
    semifinal, qualification = RULES['percent_in_semifinal'], RULES['percent_in_qualification']
    if place <= 8:
        return RULES['percent_by_final_place'][place - 1]
    if place <= 24:
        return semifinal['9'] - (semifinal['9'] - semifinal['24']) * (place - 9) / 15
    if place <= 30:
        return qualification['25'] - (qualification['25'] - qualification['30']) * (place - 25) / 5
    return 0


def left_out(last_place, earned):
    """Earned the next phase, but the country already had its places there."""
    return {'last': last_place, 'phase': last_place + 1, 'merit': earned}[RULES['left_out_by_country_limit']]


def place_of(row, finalists, semifinalists):
    final, semifinal, qualification = row['rank_final'], row['rank_semifinal'], row['rank_qualif']
    if final:
        return int(final)
    if semifinal:
        if finalists and semifinal <= finalists:
            return left_out(finalists, int(semifinal))
        return max(int(semifinal), finalists + 1 if finalists else 9)
    if not qualification:
        return None
    if semifinalists:
        if qualification <= semifinalists:
            return left_out(semifinalists, max(int(qualification), finalists + 1))
        return int(qualification)
    if finalists and qualification <= finalists:   # straight from the qualification to the final
        return left_out(finalists, int(qualification))
    return int(qualification)


def points_of(entry, code, place):
    ladder = 'olympic_event' if entry['category'] in OLYMPIC_EVENTS else 'other_events'
    value = RULES['value_of_competition'][ladder].get(code)
    if not value or place is None:
        return 0
    if place == 1:
        return RULES['value_for_the_winner'][ladder].get(code, value)
    return round(percent(place) * value / 100)


def scored(db, year):
    """(category, wg_ids, gymnasts, country, code, points) of every entry that takes points, one competition after the other."""
    events = defaultdict(list)
    for row in db.execute("""SELECT * FROM event_results WHERE level = 'senior' AND year = ? AND wg_ids IS NOT NULL
            AND category NOT LIKE '%Team%' ORDER BY event_id, category, rowid""", (year,)):
        events[row['event_id'], row['category']].append(row)
    for rows in events.values():
        code = competition_code(rows[0]['event'])
        finalists, semifinalists = (sum(row[phase] is not None for row in rows) for phase in ('rank_final', 'rank_semifinal'))
        for row in rows:
            points = points_of(row, code, place_of(row, finalists, semifinalists))
            if points > 0:
                yield row['category'], row['wg_ids'], row['gymnasts'], row['country'], code, points


def counted(results):
    """The points of a season from its [(code, points)]: some kinds of competition only count with the best results of the athlete."""
    total = sum(points for _, points in results)
    for rule in RULES['best_results_that_count']:
        of_this_kind = sorted((points for code, points in results if code in rule['competitions']), reverse=True)
        total -= sum(of_this_kind[rule['best']:])
    return total


def season(db, year, countries=None):
    """{category: [(wg_ids, gymnasts, country, points)]}, best first. countries: only these federations, or everyone."""
    today = {str(wg_id): country for wg_id, country in db.execute('SELECT wg_id, country_code FROM athletes')}
    entries = {}
    for category, members, names, country, code, points in scored(db, year):
        entry = entries.setdefault((category, members), {'country': NEUTRAL, 'results': []})
        entry['names'] = names
        entry['results'].append((code, points))
        if country != NEUTRAL:
            entry['country'] = country
    ranking = defaultdict(list)
    for (category, members), entry in entries.items():
        country = entry['country']
        if country == NEUTRAL:
            country = today.get(members.split('|')[0], NEUTRAL)
        if countries is None or country in countries:
            ranking[category].append((members, entry['names'], country, counted(entry['results'])))
    return {category: sorted(rows, key=lambda row: (-row[3], row[1])) for category, rows in ranking.items()}


def by_country(rows):
    points = defaultdict(int)
    for _, _, country, own in rows:
        points[country] += own
    return sorted(points.items(), key=lambda pair: -pair[1])


def display(gymnasts):
    """'BUDIO Ana / SILVA Rui' becomes 'Ana Budio & Rui Silva'."""
    return ' & '.join(common.result_name(name) for name in gymnasts.split(' / '))


def collect(db):
    seasons = {}
    for year in RULES['seasons_shown']:
        ranking = season(db, int(year))
        seasons[year] = {category: {
            'athletes': [{'wg_ids': members.split('|'), 'name': display(names), 'country': country, 'points': points}
                         for members, names, country, points in rows[:SHOWN]],
            'countries': [{'country': country, 'points': points} for country, points in by_country(rows)[:SHOWN]],
        } for category, rows in sorted(ranking.items()) if category in EVENTS}
    return {'seasons': seasons}


def build():
    return common.write_site_data(FILE, collect(common.database()))
