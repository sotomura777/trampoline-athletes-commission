"""Results worth posting: the latest individual results, and the best medals of a career."""
import re
from collections import defaultdict

EVENT_NAMES = {
    'Individual': ('TRA', 'trampoline'),
    'Double-Mini': ('DMT', 'double mini'),
    'Tumbling': ('TUM', 'tumbling'),
    'Synchro': ('TRA', 'synchronised trampoline'),
    'Team Trampoline': ('TRA', 'trampoline team'),
    'Team Double-Mini': ('DMT', 'double mini team'),
    'Team Tumbling': ('TUM', 'tumbling team'),
}
INDIVIDUAL = ('Individual', 'Double-Mini', 'Tumbling')
PHASES = (('final', 'Finalist'), ('semifinal', 'Semifinalist'), ('qualif', 'Result'))
MEDALS = {1: 'Gold medal', 2: 'Silver medal', 3: 'Bronze medal'}


def competition(event, rules):
    for rule in rules['competitions']:
        if re.search(rule['pattern'], event, flags=re.I):
            return rule
    return None


def competition_title(event, rules):
    rule = competition(event, rules)
    if rule:
        return rule['name']
    plain = re.sub(r'\b(19|20)\d\d\b|^\d+(st|nd|rd|th) |Senior ', '', event)
    return re.sub(r'\s+', ' ', plain).strip(' -')


def city_title(title, year, city):
    place = f', {city.split(",")[0].title()}' if city else ''
    return f'{title} {year}{place}'


def event_title(db, event_id, rules):
    row = db.execute('SELECT event, year, city FROM event_results WHERE event_id = ? LIMIT 1', (event_id,)).fetchone()
    return city_title(competition_title(row['event'], rules), row['year'], row['city'])


def ordinal(place):
    ending = 'th' if 10 <= place % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(place % 10, 'th')
    return f'{place}{ending}'


def person(gymnast):
    """'ALBUQUERQUE Gabriel' becomes 'Gabriel Albuquerque'."""
    words = gymnast.split()
    first = [word for word in words if not word.isupper()]
    last = [word.title() for word in words if word.isupper()]
    return ' '.join(first + last)


def last_phase(row):
    for phase, label in PHASES:
        if row[f'rank_{phase}']:
            return phase, label, int(row[f'rank_{phase}']), row[f'score_{phase}']
    return None


def caption(row, gender, kind, wg_id, score, rules):
    text = f"{'mixed' if gender == 'Mixed' else gender.lower() + chr(39) + 's'} {EVENT_NAMES[kind][1]}"
    if kind == 'Synchro':
        partners = [person(name) for name, other in zip(row['gymnasts'].split(' / '), row['wg_ids'].split('|'))
                    if int(other) != wg_id]
        if partners:
            text += f' with {partners[0]}'
    elif kind in INDIVIDUAL and score and score >= rules['smallest_score_shown'][EVENT_NAMES[kind][0]]:
        text += f', {score:.2f} points'
    return text


def as_moment(row, wg_id, rules):
    gender, _, kind = row['category'].partition(' ')
    reached = last_phase(row)
    if kind not in EVENT_NAMES or not reached:
        return None
    phase, label, place, score = reached
    medal = phase == 'final' and place <= 3
    rule = competition(row['event'], rules)
    event_order = 'olympic' if kind == 'Individual' else 'other'
    if medal:
        label = rule['champion'] if place == 1 and rule else MEDALS[place]
    return {
        'id': f"{row['event_id']}-{row['category']}".lower().replace(' ', '-'),
        'kind': 'medal' if medal else 'result',
        'discipline': EVENT_NAMES[kind][0],
        'label': label,
        'value': ordinal(place),
        'caption': caption(row, gender, kind, wg_id, score, rules),
        'event': city_title(competition_title(row['event'], rules), row['year'], row['city']),
        'place': place,
        'individual': kind in INDIVIDUAL,
        'importance': rule['importance'][event_order] if rule else len(rules['competitions']),
    }


def choose(moments, rules):
    """The latest individual results, then the best medals of the career that are not among them."""
    latest = [moment for moment in moments if moment['individual']][:rules['recent_results']]
    medals = [moment for moment in moments if moment['kind'] == 'medal' and moment not in latest]
    medals.sort(key=lambda moment: (moment['importance'], not moment['individual'], moment['place']))
    hidden = ('place', 'individual', 'importance')
    return [{key: value for key, value in moment.items() if key not in hidden}
            for moment in latest + medals[:rules['best_medals']]]


def by_athlete(db, rules):
    found = defaultdict(list)
    for row in db.execute("SELECT * FROM event_results WHERE level = 'senior' AND wg_ids IS NOT NULL ORDER BY start DESC"):
        for wg_id in {int(part) for part in str(row['wg_ids']).split('|') if part.isdigit()}:
            moment = as_moment(row, wg_id, rules)
            if moment:
                found[wg_id].append(moment)
    return {wg_id: choose(moments, rules) for wg_id, moments in found.items()}
