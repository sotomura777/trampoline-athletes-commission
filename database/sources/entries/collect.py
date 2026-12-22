"""Collects the official entry lists, starting orders and results of trampoline gymnastics.

    python3 database/sources/entries/collect.py --report report.md

It only downloads what is new since the last time, writes CSV files and a report of what changed and of what needs a person to look at.
It publishes nothing: the robot (.github/workflows/collect.yml) puts the changes in a pull request, and the owner decides.
"""
import argparse
import json
import tempfile
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import european_entries
import official
import pdf_words
import registration_tables
import starting_order
from athletes import AthleteIndex
from storage import Storage

RULES = json.loads((Path(__file__).resolve().parents[2] / 'rules' / 'collection.json').read_text(encoding='utf-8'))


def download(folder, name, url):
    path = Path(folder) / f'{name}.pdf'
    path.write_bytes(official.get(url))
    return path


def read_names(folder, lists, european, index):
    """The athletes entered, with their groups when the starting order is out."""
    reader = european_entries if european else registration_tables
    names = download(folder, 'nominative', lists['nominative']['url'])
    entries, problems = reader.read_nominative(names)
    if 'starting_order' in lists:
        order = download(folder, 'order', lists['starting_order']['url'])
        rows = starting_order.rows_of(pdf_words.text_of(order))
        if not rows:
            problems.append('the starting order has a layout that is not read yet')
        elif pdf_words.day_of(order) > pdf_words.day_of(names):
            entries = starting_order.as_entries(rows, entries)   # late changes are only made in the newest list
        else:
            problems += starting_order.add_groups(entries, rows)
    return entries, problems + index.identify(entries, official.search_athletes)


def collect_lists(event, lists, european, storage, index):
    """Reads the lists of one competition that are new. Returns the lines of the report."""
    new = [kind for kind, found in lists.items() if storage.is_new(event['id'], kind, found['url'])]
    lines = []
    with tempfile.TemporaryDirectory() as folder:
        if 'definitive' in new:
            lines += attempt(event, 'definitive', lambda: save_countries(folder, event, lists, storage))
        if 'nominative' in lists and {'nominative', 'starting_order'} & set(new):
            lines += attempt(event, 'nominative', lambda: save_names(folder, event, lists, european, storage, index))
    for kind in new:
        storage.mark_read(event['id'], kind, lists[kind])
    return lines


def attempt(event, kind, job):
    """One list that cannot be read must not stop the others."""
    try:
        return job()
    except Exception as error:   # any failure goes to the report, for a person to see
        return [f'- ⚠ The {kind} list could not be read ({error}). The data from before was kept.']


def save_countries(folder, event, lists, storage):
    counts, problems = registration_tables.read_definitive(download(folder, 'definitive', lists['definitive']['url']))
    storage.replace('definitive', event, counts)
    countries = len({count['country'] for count in counts})
    return [f'- Definitive entries: {countries} countries.'] + warnings(problems)


def save_names(folder, event, lists, european, storage, index):
    entries, problems = read_names(folder, lists, european, index)
    came_in, went_out = storage.save_entries(event, entries)
    athletes = len({(entry['country'], entry['lastname'], entry['firstname']) for entry in entries})
    lines = [f'- Nominative entries: {athletes} athletes from {len({entry["country"] for entry in entries})} countries.']
    lines += [f'- In: {name}' for name in came_in] + [f'- Out: {name}' for name in went_out]
    return lines + warnings(problems)


def warnings(problems):
    return [f'- ⚠ {problem}' for problem in problems]


def decided(rows):
    """The events that already have a winner of the final. Before that, a place would be the one of the qualification."""
    over = {(row['age_category'], row['category']) for row in rows if row['rank_final'] == 1}
    return [row for row in rows if (row['age_category'], row['category']) in over]


def small_finals(rows):
    """While the competition runs, a final with few names may still be going on: a person has to look."""
    finals = Counter((row['age_category'], row['category']) for row in rows if row['rank_final'])
    return [f'{age}, {category}: only {size} in the final. Check that it is over.' for (age, category), size in finals.items()
            if size < RULES['finalists']]


def collect_results(event, today, storage):
    is_over = event['endevent'] < today.isoformat()
    rows = official.results(event['id'])
    if not is_over:
        rows = decided(rows)
    if not rows or not storage.save_results(event, rows):
        return []
    lines = [f'- Official results: {len(rows)} athletes, pairs and teams.']
    if not is_over:
        lines += ['- The competition is not over: only the events with a final are here.', *warnings(small_finals(rows))]
    return lines


def lists_for(event, detail):
    """(lists, whether they come from European Gymnastics)."""
    page = RULES['european_pages'].get(str(event['id']))
    return (official.european_lists(page), True) if page else (official.world_lists(detail), False)


def is_followed(event, detail):
    return str(event['id']) in RULES['european_pages'] or (detail.get('level') or {}).get('name') in RULES['entry_levels']


def upcoming(today):
    first, last = today - timedelta(days=RULES['days_after']), today + timedelta(days=RULES['days_ahead'])
    return official.calendar(first, last)


def running(today):
    """The competitions of today, and the ones that have just ended."""
    first = (today - timedelta(days=RULES['days_of_hourly_results_after'])).isoformat()
    return [event for event in upcoming(today) if event['startevent'] <= today.isoformat() and event['endevent'] >= first]


def collect(today, storage, index, only=None):
    report = []
    for event in upcoming(today):
        if only and event['id'] not in only:
            continue
        lines = attempt(event, 'official', lambda event=event: collect_event(event, today, storage, index))
        if lines:
            report += [f"## {event['title']}, {event['city']['name'].title()}, {event['startevent']}", '', *lines, '']
    storage.write()
    return report


def collect_event(event, today, storage, index):
    lines, detail = [], official.event(event['id'])
    if is_followed(event, detail):
        storage.save_event(event, detail)
        lines += collect_lists(event, *lists_for(event, detail), storage, index)
    if event['hasresults'] and event['startevent'] <= today.isoformat():
        lines += collect_results(event, today, storage)
    return lines


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument('--report', type=Path, help='where to write what changed')
    options.add_argument('--today', type=date.fromisoformat, default=date.today(), help='collect as if it were this day')
    options.add_argument('--event', type=int, action='append', help='only this competition')
    options.add_argument('--list', action='store_true', help='only write the ids of the competitions in the calendar')
    options.add_argument('--running', action='store_true', help='with --list: only the competitions of today')
    chosen = options.parse_args()
    if chosen.list:
        print('\n'.join(str(event['id']) for event in (running if chosen.running else upcoming)(chosen.today)))
        return
    report = collect(chosen.today, Storage(), AthleteIndex.from_files(), chosen.event)
    text = '\n'.join(report)
    print(text or 'Nothing new.')
    if chosen.report:
        chosen.report.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
