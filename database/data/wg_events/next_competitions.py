"""Asks World Gymnastics for the competitions of the coming seasons and writes calendar.json.

    python3 database/data/wg_events/next_competitions.py

Run by hand when the calendar changes. The home page, /live, /predict, /race and /calendar read it.
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from database.sources.entries import official  # noqa: E402 (after the path of the repository)

CALENDAR = Path(__file__).with_name('calendar.json')
YEARS_AHEAD = 2
LEFT_OUT = ('canceled', 'postponed')


def main():
    today = datetime.date.today()
    found = official.calendar(today.isoformat(), f'{today.year + YEARS_AHEAD}-12-31')
    events = sorted((event for event in found if event['status'] not in LEFT_OUT), key=lambda event: event['startevent'])
    if not events:
        raise SystemExit('No competition came back: calendar.json stays as it was.')
    CALENDAR.write_text(json.dumps({'data': events}, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(len(events), 'competitions')


if __name__ == '__main__':
    main()
