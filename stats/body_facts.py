"""What the body does in the air, told with comparisons: height, G, force, time, speed, rotation and ages, for the page /feats.

The flight times and the ages come from the database, the things they are compared with from database/sources/facts/body_comparisons.csv.
The words and the choices: database/rules/body_facts.json. Heights and speeds are estimates, worked out from the time of flight.
"""
from stats import common

COVERAGE = 'Chosen routines and the finals of one World Championships; ages of the senior Worlds and of the Olympic medallists.'
HALF_UP = 1e-6   # 19.685 is written 19.69, as in the results


def comparisons():
    return {row['id']: row | {'value': float(row['value'])} for row in common.read_facts('body_comparisons.csv')}


def flight(db, routine):
    """The official time of flight of one routine, in seconds."""
    query = 'SELECT time_of_flight FROM exercises WHERE wg_id = ? AND event_id = ? AND phase = ? AND exercise_no = ?'
    return db.execute(query, (str(routine['wg_id']), routine['event_id'], routine['phase'], routine['exercise'])).fetchone()[0]


def average_final(db, event_id, gender):
    """The average time of flight of the complete routines of a trampoline final."""
    query = """SELECT avg(time_of_flight) FROM major_routines
        WHERE event_id = ? AND gender = ? AND discipline = 'TRA' AND phase = 'final' AND completed = 1"""
    return db.execute(query, (event_id.removeprefix('wg'), gender)).fetchone()[0]


def average_jump(seconds, rules, bed):
    """The average jump of a routine: a body thrown up and falling back, without air resistance."""
    air = seconds / rules['jumps_in_a_routine']
    rise = rules['gravity'] * air ** 2 / 8
    speed = rules['gravity'] * air / 2 * 3.6
    return {'air': round(air, 4), 'rise': round(rise, 3), 'feet': round(bed + rise, 2), 'speed': round(speed, 1)}


def ages_at_worlds(db, event_id):
    return db.execute("""SELECT min(e.year - a.year_of_birth), max(e.year - a.year_of_birth)
        FROM exercises e JOIN athletes a ON a.wg_id = e.wg_id WHERE e.event_id = ? AND e.level = 'senior'""", (event_id,)).fetchone()


def medallist_ages(db, gender=''):
    """The average age of the individual Olympic medallists of trampoline, all of them or only the women or the men."""
    query = """SELECT avg(c.year - a.year_of_birth)
        FROM results r JOIN athletes a USING(wg_id) JOIN competitions c USING(competition_id)
        WHERE c.family = 'Olympic Games' AND r.discipline = 'TRA' AND r.rank_final <= 3 AND r.gender LIKE ?"""
    return db.execute(query, (gender or '%',)).fetchone()[0]


def age_of(db, athlete):
    born = db.execute('SELECT year_of_birth FROM athletes WHERE wg_id = ?', (athlete['wg_id'],)).fetchone()[0]
    return int(athlete['year'] - born)


def measure(db, rules, outside):
    """Every number the words may need, by name."""
    seconds = {who: flight(db, routine) for who, routine in rules['routines'].items()}
    final = rules['final_of']
    seconds |= {gender: average_final(db, final['event_id'], gender) for gender in ('Men', 'Women')}
    jumps = {who: average_jump(time, rules, outside['bed_height']['value']) for who, time in seconds.items() if who != 'triples'}
    youngest, oldest = ages_at_worlds(db, final['event_id'])
    given = {name: row['value'] for name, row in outside.items()}
    given = {name: int(value) if value == int(value) else value for name, value in given.items()}
    return given | {
        'jumps': jumps, 'year': final['year'], 'person_kg': rules['person_kg'], 'vinyl_turns': rules['vinyl_turns'],
        'flight': seconds['man'] + HALF_UP, 'rise': jumps['man']['rise'],
        'speed': jumps['man']['speed'], 'speed_woman': jumps['woman']['speed'],
        'push_kg': int(round(given['push'] / rules['gravity'], -1)),
        'triples_flight': seconds['triples'], 'turns': given['ten_triples'] / seconds['triples'] * 60,
        'youngest': int(youngest), 'oldest': int(oldest), 'oldest_olympian': age_of(db, rules['oldest_olympian']),
        'medallists': round(medallist_ages(db)), 'medallists_women': medallist_ages(db, 'Women'),
        'medallists_men': medallist_ages(db, 'Men'), 'veteran': given['oldest_veteran'],
    }


def write(lines, numbers):
    """The text of a rule, one string or its lines, with the numbers in place."""
    return (lines if isinstance(lines, str) else ' '.join(lines)).format(**numbers)


def height(choice, numbers):
    jump = numbers['jumps'][choice['who']]
    words = {key: write(choice[key], numbers | jump) for key in ('button', 'title', 'beside', 'text')}
    return words | {'woman': choice['woman']} | jump


def panel(rule, numbers, outside):
    words = {key: write(rule[key], numbers) for key in ('title', 'text', 'hint') if key in rule}
    sources = [{'name': outside[name]['source'], 'url': outside[name]['url']} for name in rule['sources']]
    return {'id': rule['id']} | words | {'detail': [write(lines, numbers) for lines in rule['detail']], 'sources': sources}


def load(rule, numbers):
    return {'name': rule['name'], 'g': rule.get('g') or numbers[rule['from']]} | ({'more': True} if rule.get('more') else {})


def collect(db, rules):
    outside = comparisons()
    numbers = measure(db, rules, outside)
    return {
        'coverage': COVERAGE, 'estimated': True,
        'panels': [panel(rule, numbers, outside) for rule in rules['panels']],
        'heights': [height(choice, numbers) for choice in rules['heights']],
        'gravity': rules['gravity'], 'bed': numbers['bed_height'], 'contact': numbers['contact'], 'speed_limit': rules['speed_limit_kmh'],
        'loads': [load(rule, numbers) for rule in rules['loads']],
        'race': {'gymnast': round(numbers['flight'], 3), 'runner': numbers['bolt_200']},
        'spin': {'gymnast': round(numbers['turns'], 1), 'vinyl': numbers['vinyl_turns']},
        'ages': [{'id': rule['from'], 'age': numbers[rule['from']], 'name': write(rule['name'], numbers)} for rule in rules['ages']],
    }


def build():
    db = common.database()
    return common.write_site_data('body_facts.json', collect(db, common.rule_json('body_facts.json')))
