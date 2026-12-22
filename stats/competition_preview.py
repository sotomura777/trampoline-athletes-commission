"""Who arrives in form at a competition: the entered athletes, the favourites, the duels, the groups and, afterwards, what happened.

Everything comes from the 12 months before the first day, except the block "result". Writes site/data/previews/<event_id>.json.
"""
import csv
import json
import sqlite3
from collections import defaultdict
from itertools import combinations

from stats import preview_story as story
from stats.history import CATEGORY, FORM, ROOT, competitor_of, display_name, form_of, meetings, places_of, results_of, window_start

OUTPUT = ROOT / 'site/data/previews'
ORDER = [(discipline, gender) for discipline in CATEGORY for gender in ('Women', 'Men', 'Mixed')]


def era_start():
    """Scores are only compared inside the current era of the Code of Points."""
    with open(ROOT / 'database/rules/eras.csv', encoding='utf-8') as file:
        return max(int(row['from_year']) for row in csv.DictReader(file) if row['group'] == 'TRA')


def competition(db, event_id):
    """Date and place, from the results if there are any, or from the calendar."""
    row = db.execute('SELECT start, event, city, host FROM event_results WHERE event_id = ?', (event_id,)).fetchone()
    if not row:
        row = db.execute('SELECT start, title, city, host FROM calendar WHERE event_id = ?', (event_id,)).fetchone()
    last_day = db.execute('SELECT end FROM calendar WHERE event_id = ?', (event_id,)).fetchone()
    return {'event_id': event_id, 'start': row[0], 'end': last_day and last_day[0], 'title': row[1], 'city': row[2], 'host': row[3]}


def entered(db, event_id):
    """How many athletes and countries are on the list of names."""
    row = db.execute('''SELECT COUNT(DISTINCT country || lastname || firstname), COUNT(DISTINCT country)
        FROM entries WHERE event_id = ?''', (event_id,)).fetchone()
    return {'athletes': row[0], 'countries': row[1]}


def rivals_of(db, event_id, discipline, gender):
    """The competitors entered: athletes, or pairs with both names known."""
    rows = db.execute('''SELECT country, entry, wg_id, lastname, firstname, qualification_group, start FROM entries
        WHERE event_id = ? AND discipline = ? AND gender = ? ORDER BY country, entry, lastname''',
                      (event_id, discipline, gender)).fetchall()
    units = defaultdict(list)
    for row in rows:
        units[row[0], row[1] if discipline == 'SYN' else row[3:5]].append(row)
    rivals = []
    for (country, _), members in units.items():
        if any(row[2] is None for row in members) or len(members) != (2 if discipline == 'SYN' else 1):
            continue
        key = competitor_of('|'.join(str(row[2]) for row in members))
        rivals.append({'key': key, 'wg_ids': [int(row[2]) for row in members], 'country': country,
                       'name': ' & '.join(display_name(f'{row[3]} {row[4]}') for row in members),
                       'group': members[0][5], 'start': members[0][6]})
    return rivals


def add_form(rivals, recent, discipline):
    for rival in rivals:
        history = recent.get(rival['key'], [])
        last = history[-FORM['competitions']:]
        scores = [place.score for place in history if place.score] if discipline == 'TRA' else []
        rival.update(form=form_of(history), best_score=max(scores, default=None), last_places=[
            {'event_id': place.event_id, 'city': place.city.title(), 'start': place.start, 'place': place.place} for place in last])
    rivals.sort(key=lambda rival: (-rival['form'], rival['name']))


def predicted_final(rivals, discipline):
    """The best form indexes, with the limit per country of the real final."""
    limit = FORM['finalists_per_country']['pair' if discipline == 'SYN' else 'individual']
    chosen, per_country = [], defaultdict(int)
    for rival in rivals:
        if len(chosen) < FORM['finalists'] and rival['form'] and per_country[rival['country']] < limit:
            chosen.append(rival)
            per_country[rival['country']] += 1
    return chosen


def closest_duels(favourites, recent):
    """Even rivalries (one win of difference at most) between the best forms, each name once."""
    pairs = []
    for one, other in combinations(favourites, 2):
        wins, losses = meetings(recent[one['key']], recent[other['key']])
        if wins + losses >= FORM['duel_meetings'] and abs(wins - losses) <= 1:
            pairs.append((min(one['form'], other['form']), wins + losses, one, other))
    pairs.sort(key=lambda pair: pair[:2], reverse=True)
    chosen, used = [], set()
    for *_, one, other in pairs:
        if not {one['key'], other['key']} & used and len(chosen) < FORM['duels']:
            chosen.append(story.duel(one, other, recent))
            used |= {one['key'], other['key']}
    return chosen


def result_of(db, event_id, discipline, gender, expected):
    """The real final and how many of the expected finalists were in it. None before the competition."""
    finals = [row for row in results_of(db, discipline, gender, event_id=event_id) if row.final]
    if not finals:
        return None
    finals.sort(key=lambda row: row.final)
    right = {rival['key'] for rival in expected} & {row.competitor for row in finals}
    return {'finalists': [{'place': int(row.final), 'wg_ids': [int(wg_id) for wg_id in row.competitor.split('|')], 'country': row.country,
                           'name': ' & '.join(display_name(name) for name in row.names.split(' / ')), 'score': row.final_score}
                          for row in finals],
            'expected_finalists': len(expected), 'expected_who_made_it': len(right)}


def block(db, event, discipline, gender):
    rivals = rivals_of(db, event['event_id'], discipline, gender)
    if not rivals:
        return None
    since = max(window_start(event['start']), f'{era_start()}-01-01')
    recent = places_of(results_of(db, discipline, gender, before=event['start'], since=since))
    everything = places_of(results_of(db, discipline, gender, before=event['start']))
    add_form(rivals, recent, discipline)
    expected = predicted_final(rivals, discipline)
    favourites = expected[:FORM['favourites']]
    groups = defaultdict(list)
    for rival in sorted(rivals, key=lambda rival: rival['start'] or 0):
        if rival['group']:
            groups[rival['group']].append(rival['wg_ids'])
    found = {
        'discipline': discipline, 'gender': gender,
        'favourites': [{'wg_ids': rival['wg_ids'], **story.favourite(rival, recent[rival['key']])} for rival in favourites],
        'expected_final': [rival['wg_ids'] for rival in expected],
        'duels': closest_duels(expected, recent),
        'storylines': story.storylines(rivals, expected, recent, everything, event),
        'groups': [{'group': int(number), 'order': groups[number]} for number in sorted(groups)],
        'result': result_of(db, event['event_id'], discipline, gender, expected),
    }
    found['entries'] = [{key: value for key, value in rival.items() if key != 'key'} for rival in rivals]
    return found


def preview(db, event_id):
    event = competition(db, event_id)
    read_on, title, url = db.execute(
        "SELECT read_on, title, url FROM entry_files WHERE event_id = ? AND kind = 'nominative'", (event_id,)).fetchone()
    changes = [dict(zip(('seen_on', 'change', 'wg_id', 'country', 'name', 'discipline', 'gender'), row)) for row in db.execute(
        "SELECT seen_on, change, wg_id, country, lastname || ' ' || firstname, discipline, gender FROM entry_changes WHERE event_id = ?",
        (event_id,))]
    blocks = [block(db, event, discipline, gender) for discipline, gender in ORDER]
    return {
        'updated': read_on, 'estimated': False,
        'coverage': 'Entries: official list. Form: official senior results of the 12 months before the first day.',
        'source': {'title': title, 'url': url}, 'event': event, 'changes': changes,
        'entered': entered(db, event_id),
        'events': [found for found in blocks if found],
    }


def short_name(title):
    """The official title in the words of the site: "39th Trampoline & Tumbling World Championships" -> "World Championships"."""
    return next((name for part, name in FORM['competition_names'].items() if part.lower() in title.lower()), title)


def index_of(events):
    """The competitions with a preview, the latest first."""
    rows = [{'event_id': event['event_id'], 'name': short_name(event['title']), 'city': event['city'].title(),
             'start': event['start'], 'end': event['end']} for event in events]
    return sorted(rows, key=lambda row: row['start'], reverse=True)


def write(name, content):
    text = json.dumps(content, ensure_ascii=False, separators=(',', ':'), default=int)
    (OUTPUT / f'{name}.json').write_text(text + '\n', encoding='utf-8')


def build():
    """Writes one file per competition with a list of names, and the list of them. Returns a line for the log."""
    db = sqlite3.connect(ROOT / 'database/trampoline.sqlite')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    events = []
    for (event_id,) in db.execute('SELECT DISTINCT event_id FROM entries ORDER BY event_id').fetchall():
        found = preview(db, event_id)
        write(event_id, found)
        events.append(found['event'])
    write('index', index_of(events))
    db.close()
    return f'{len(events)} competitions'
