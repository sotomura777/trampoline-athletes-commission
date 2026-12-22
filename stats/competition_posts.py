"""Posts of a competition: what each athlete can share as soon as the results are on the site.

One entry per athlete and event, whatever the place, from every country. Writes site/data/posts/<event_id>.json for the
competitions that have a page (`stats/competition_preview.py`). Their shape is in docs/data-contract.md.
"""
import json
from collections import defaultdict

from stats import common, share_card_results as results

FOLDER = 'posts'
SITE = json.loads((common.ROOT / 'tools' / 'site_config.json').read_text(encoding='utf-8'))
TEXT = common.rule_json('competition_posts.json')
# how the page of the competition names the events
EVENTS = {'Individual': 'TRA', 'Synchro': 'SYN', 'Double-Mini': 'DMT', 'Tumbling': 'TUM'}


def score_of(row, kind, rules):
    """The score of the last round, when it is one complete routine worth showing. None for pairs."""
    phase, _, _, score = results.last_phase(row)
    smallest = rules['smallest_score_shown'][results.EVENT_NAMES[kind][0]]
    if kind not in results.INDIVIDUAL or not score or score < smallest:
        return None
    decimals = rules['metrics'][results.EVENT_NAMES[kind][0]]['score']['decimals']
    return f'{score:.{decimals}f}', TEXT['score_captions'][phase]


def instagram_text(moment, score):
    """The words to paste under the image."""
    lines = [f"{moment['label']}, {moment['caption'].partition(', ')[0]}.", f"{moment['event']}."]
    if moment['kind'] != 'medal':
        lines[0] = f"{moment['value']} place, {moment['caption'].partition(', ')[0]}."
    if score:
        lines[1] += f' {score[0]} points.'
    return '\n'.join(lines)


def ending():
    """The last lines of every caption."""
    return f"{TEXT['invitation']} {SITE['site_url'].split('//')[1].strip('/')}\n{' '.join(TEXT['hashtags'])}"


def post(row, wg_id, rules, people):
    kind = row['category'].partition(' ')[2]
    moment = results.as_moment(row, wg_id, rules)
    score = score_of(row, kind, rules)
    if moment['kind'] != 'medal':
        moment['label'] = TEXT['labels'][results.last_phase(row)[0]]
    shown = {key: moment[key] for key in ('kind', 'discipline', 'label', 'value', 'caption', 'event', 'partner') if moment.get(key)}
    shown['wg_id'] = wg_id
    shown['text'] = instagram_text(moment, score)
    if kind == 'Synchro':
        shown['caption'] = moment['caption'].partition(' with ')[0]
        if moment['partner']:
            shown['partner'] = {**moment['partner'], 'gender': people.get(int(moment['partner']['id']), {}).get('gender')}
    if score:
        shown['score'], shown['score_caption'] = score
        shown['first'] = 'place' if results.last_phase(row)[0] in TEXT['place_first'] else 'score'
    return shown


def posts_of(db, event_id, rules, people):
    events, athletes = defaultdict(list), {}
    for row in db.execute("SELECT * FROM event_results WHERE event_id = ? AND level = 'senior' AND wg_ids IS NOT NULL", (event_id,)):
        gender, _, kind = row['category'].partition(' ')
        if kind not in EVENTS or not results.last_phase(row):
            continue
        for wg_id in (int(part) for part in row['wg_ids'].split('|') if part.isdigit()):
            if wg_id in people:
                athletes[wg_id] = people[wg_id]
                events[f'{EVENTS[kind]}-{gender}'].append(post(row, wg_id, rules, people))
    for own in events.values():
        own.sort(key=lambda entry: (athletes[entry['wg_id']]['last'], athletes[entry['wg_id']]['first'], entry['wg_id']))
    return {'event_id': event_id, 'ending': ending(), 'athletes': athletes, 'events': dict(sorted(events.items()))}


def everybody(db):
    people = {}
    for row in db.execute('SELECT * FROM athletes ORDER BY wg_id'):
        first, last = (row['firstname'] or '').strip(), (row['lastname'] or '').strip()
        people[row['wg_id']] = {'first': first, 'last': last.title() if last.isupper() else last,
                                'country': row['country_code'], 'gender': row['gender']}
    return people


def build():
    db = common.database()
    rules = common.rule_json('share_cards.json') | {'medal_order': common.rule_json('medal_order.json')}
    people = everybody(db)
    for old in (common.SITE_DATA / FOLDER).glob('*.json'):
        old.unlink()
    competitions = json.loads((common.SITE_DATA / 'previews' / 'index.json').read_text(encoding='utf-8'))
    written = []
    for competition in competitions:
        found = posts_of(db, competition['event_id'], rules, people)
        if found['events']:
            written.append(common.write_site_data(f"{FOLDER}/{competition['event_id']}.json", found))
    return ', '.join(written)
