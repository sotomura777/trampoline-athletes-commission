"""Results worth posting: the latest individual results, the best medals of a career and the synchronised pairs."""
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


def importance(row, kind, place, rules):
    """Place of the competition in the order decided by the owner (`medal_order.json`): the smaller, the more important.
    One career mixes the Olympic event with the others, so both are read on the longer list, the one of the Olympic event."""
    olympic = kind == 'Individual'
    order = rules['medal_order']['olympic_event']
    rule = competition(row['event'], rules)
    code = rule['code'] if rule else ''
    if olympic and code == 'E' and place == 1:
        code = 'E1'
    if olympic and code == 'WC' and rules['olympic_qualifying_pattern'] in row['event']:
        code = 'OQ'
    if code in order:
        return order.index(code)
    is_first_of_the_other_events = not olympic and code == rules['medal_order']['other_events'][0]
    return 0 if is_first_of_the_other_events else len(order)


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


def partner_of(row, wg_id):
    for name, other in zip(row['gymnasts'].split(' / '), row['wg_ids'].split('|')):
        if other.isdigit() and int(other) != wg_id:
            words = name.split()
            return {'id': other, 'first': ' '.join(word for word in words if not word.isupper()),
                    'last': ' '.join(word.title() for word in words if word.isupper()), 'country': row['country']}
    return None


def single_scores(row, kind, rules):
    """The scores of single routines in this competition, for the best score of the season."""
    if row['year'] < rules['single_routine_scores_from'] or kind not in INDIVIDUAL:
        return []
    phases = ['score_semifinal', 'score_final'] + (['score_qualif'] if kind == 'Individual' else [])
    limit = rules['plausible_maximum'][EVENT_NAMES[kind][0]]['score']
    return [row[phase] for phase in phases if row[phase] and row[phase] <= limit]


def as_moment(row, wg_id, rules):
    gender, _, kind = row['category'].partition(' ')
    reached = last_phase(row)
    if kind not in EVENT_NAMES or not reached:
        return None
    phase, label, place, score = reached
    medal = phase == 'final' and place <= 3
    rule = competition(row['event'], rules)
    if medal:
        label = rule['champion'] if place == 1 and rule else MEDALS[place]
    moment = {
        'id': f"{row['event_id']}-{row['category']}".lower().replace(' ', '-'),
        'kind': 'medal' if medal else 'result',
        'discipline': EVENT_NAMES[kind][0],
        'label': label,
        'value': ordinal(place),
        'caption': caption(row, gender, kind, wg_id, score, rules),
        'event': city_title(competition_title(row['event'], rules), row['year'], row['city']),
        'place': place,
        'individual': kind in INDIVIDUAL,
        'importance': importance(row, kind, place, rules),
        'date': row['start'],
        'final': phase == 'final',
        'scores': single_scores(row, kind, rules),
    }
    if kind == 'Synchro':
        moment['partner'] = partner_of(row, wg_id)
    return moment


def choose(moments, rules):
    """The latest individual results, the latest medals of any kind, then the best medals of the career."""
    latest = [moment for moment in moments if moment['individual']][:rules['recent_results']]
    medals = [moment for moment in moments if moment['kind'] == 'medal' and moment not in latest]
    recent_medals, medals = medals[:rules['recent_medals']], medals[rules['recent_medals']:]
    medals.sort(key=lambda moment: (moment['importance'], not moment['individual'], moment['place']))
    return latest + recent_medals + medals[:rules['best_medals']]


def choose_pairs(moments, rules):
    """The latest synchronised results, with the partner of that day."""
    pairs = [moment for moment in moments if moment.get('partner')][:rules['recent_pairs']]
    return [{**moment, 'caption': moment['caption'].partition(' with ')[0]} for moment in pairs]


def by_athlete(db, rules):
    """Every senior result of each athlete, the latest first."""
    found = defaultdict(list)
    for row in db.execute("SELECT * FROM event_results WHERE level = 'senior' AND wg_ids IS NOT NULL ORDER BY start DESC"):
        for wg_id in {int(part) for part in str(row['wg_ids']).split('|') if part.isdigit()}:
            moment = as_moment(row, wg_id, rules)
            if moment:
                found[wg_id].append(moment)
    return found
