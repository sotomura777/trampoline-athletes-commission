"""The CSV files where the collected lists live, one per year of competition."""
import csv
from datetime import date
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1]
FIRST_RESULTS = SOURCES.parent / 'data' / 'worldgymnastics_event_results.csv'

ENTRY = ['event_id', 'wg_id', 'country', 'lastname', 'firstname', 'discipline', 'gender', 'entry', 'group', 'start']
RESULT = ['event_id', 'start', 'event', 'city', 'host', 'age_category', 'category', 'result_id', 'country', 'wg_ids', 'gymnasts',
          'rank_qualif', 'score_qualif', 'rank_semifinal', 'score_semifinal', 'rank_final', 'score_final']
COLUMNS = {
    'files': ['event_id', 'kind', 'title', 'url', 'read_on'],
    'calendar': ['event_id', 'start', 'end', 'title', 'city', 'host', 'definitive_deadline', 'nominative_deadline', 'last_changes'],
    'nominative': ENTRY,
    'definitive': ['event_id', 'country', 'discipline', 'gender', 'entries'],
    'changes': ['event_id', 'seen_on', 'change', 'wg_id', 'country', 'lastname', 'firstname', 'discipline', 'gender'],
    'results': RESULT,
}


def read(path):
    if not path.exists():
        return []
    with open(path, encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def person_and_event(entry):
    person = entry['wg_id'] or f"{entry['lastname']} {entry['firstname']}"
    return person, entry['discipline'], entry['gender']


class Storage:
    """Keeps in memory the files it touched and writes them all at the end."""

    def __init__(self, folder=SOURCES, first_results=FIRST_RESULTS, today=None):
        self.folder = Path(folder)
        self.today = (today or date.today()).isoformat()
        self.tables = {}
        self.already = {row['event_id'] for row in read(first_results)}

    def path(self, name, year):
        if name == 'results':
            return self.folder / 'results' / f'{year}.csv'
        return self.folder / 'entries' / (f'{name}_{year}.csv' if year else f'{name}.csv')

    def table(self, name, year=''):
        if (name, year) not in self.tables:
            self.tables[name, year] = read(self.path(name, year))
        return self.tables[name, year]

    def is_new(self, event_id, kind, url):
        return not any(row['event_id'] == str(event_id) and row['kind'] == kind and row['url'] == url for row in self.table('files'))

    def save_event(self, event, detail):
        """Dates and place of a competition we follow, with the days when its lists close."""
        row = {'event_id': event['id'], 'start': event['startevent'], 'end': event['endevent'], 'title': event['title'],
               'city': event['city']['name'], 'host': event['city']['country']['code'],
               'definitive_deadline': detail.get('definitiveDeadline'), 'nominative_deadline': detail.get('nominativeDeadline'),
               'last_changes': detail.get('nominativeModificationDeadline')}
        others = [old for old in self.table('calendar') if old['event_id'] != str(event['id'])]
        self.tables['calendar', ''] = sorted(others + [self.as_text('calendar', row)], key=lambda item: (item['start'], item['event_id']))

    def mark_read(self, event_id, kind, found):
        rows = [row for row in self.table('files') if (row['event_id'], row['kind']) != (str(event_id), kind)]
        rows.append({'event_id': str(event_id), 'kind': kind, **found, 'read_on': self.today})
        self.tables['files', ''] = rows

    def replace(self, name, event, rows):
        """Puts the rows of one competition in the place of the old ones. Says whether anything changed."""
        year, event_id = event['startevent'][:4], str(event['id'])
        table = self.table(name, year)
        old = [row for row in table if row['event_id'] == event_id]
        new = [self.as_text(name, {'event_id': event_id, **row}) for row in rows]
        self.tables[name, year] = [row for row in table if row['event_id'] != event_id] + new
        return old != new

    @staticmethod
    def as_text(name, row):
        return {column: '' if row.get(column) is None else str(row[column]) for column in COLUMNS[name]}

    def save_entries(self, event, entries):
        """Saves the list and, from the second version on, who came in and who went out."""
        year, event_id = event['startevent'][:4], str(event['id'])
        old = {person_and_event(row): row for row in self.table('nominative', year) if row['event_id'] == event_id}
        new = {person_and_event(row): row for row in entries}
        self.replace('nominative', event, entries)
        if not old:
            return [], []
        came_in = [new[key] for key in new if key not in old]
        went_out = [old[key] for key in old if key not in new]
        for change, rows in (('in', came_in), ('out', went_out)):
            for row in rows:
                line = {**row, 'event_id': event_id, 'seen_on': self.today, 'change': change}
                self.table('changes', year).append(self.as_text('changes', line))
        return [describe(row) for row in came_in], [describe(row) for row in went_out]

    def save_results(self, event, rows):
        if str(event['id']) in self.already:
            return False
        city = event['city']
        about = {'start': event['startevent'], 'event': event['title'], 'city': city['name'], 'host': city['country']['code']}
        return self.replace('results', event, [{**about, **row} for row in rows])

    def write(self):
        for (name, year), rows in self.tables.items():
            path = self.path(name, year)
            if not rows and not path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='') as file:
                writer = csv.DictWriter(file, COLUMNS[name], lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)


def describe(row):
    return f"{row['lastname']} {row['firstname']} ({row['country']}), {row['discipline']} {row['gender']}"
