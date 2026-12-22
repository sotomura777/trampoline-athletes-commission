"""Asks World Gymnastics for the competitions of the coming seasons and writes calendar.json.

    python3 database/data/wg_events/next_competitions.py

.github/workflows/calendar.yml runs it once a day. The home page, /live, /predict, /race and /calendar read the file. The competitions of
the season of the predictions stay in it after they end, because the predictions and the results of each one are tied to them.
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from database.read_rules import rule_json  # noqa: E402 (after the path of the repository)
from database.sources.entries import official  # noqa: E402

CALENDAR = Path(__file__).with_name('calendar.json')
KEPT = ('id', 'startevent', 'endevent', 'title', 'city', 'status', 'disciplines')
LEFT_OUT = ('canceled', 'postponed')
LIMITS = rule_json('collection.json')['calendar']


def chosen(found):
    """Only what the site uses, by date, without the competitions that will not take place on the announced day."""
    events = [{key: event[key] for key in KEPT} for event in found if event['status'] not in LEFT_OUT]
    for event in events:
        event['disciplines'] = sorted(event['disciplines'], key=lambda discipline: discipline['code'])
    return sorted(events, key=lambda event: (event['startevent'], event['id']))


def check(before, after):
    """An answer that lost many competitions at once is a problem of the official page, not news."""
    lost = [event['title'] for event in before if event['id'] not in {one['id'] for one in after}]
    if not after or len(lost) > LIMITS['most_lost_in_a_day']:
        raise SystemExit(f'calendar.json stays as it was. {len(after)} competitions came back and these are missing: {lost}')


def changes(before, after):
    """One line for each competition that is new, changed or gone, for the message of the commit."""
    old = {event['id']: event for event in before}
    new = {event['id']: event for event in after}
    words = [('New', event) for key, event in new.items() if key not in old]
    words += [('Changed', event) for key, event in new.items() if key in old and old[key] != event]
    words += [('Gone', event) for key, event in old.items() if key not in new]
    return [f"{word}: {event['title']}, {event['city']['name'].title()}, {event['startevent']}" for word, event in words]


def main():
    today = datetime.date.today()
    first_day = min(today, datetime.date(rule_json('predictions.json')['season'], 1, 1))
    found = official.calendar(first_day.isoformat(), f"{today.year + LIMITS['years_ahead']}-12-31")
    before = json.loads(CALENDAR.read_text(encoding='utf-8'))['data']
    after = chosen(found)
    check(before, after)
    CALENDAR.write_text(json.dumps({'data': after}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('\n'.join(changes(before, after)))


if __name__ == '__main__':
    main()
