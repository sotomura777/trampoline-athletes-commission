"""Tables of the entry lists collected by database/sources/entries/collect.py, and the results it adds to the first collection."""
import pandas as pd


def with_new_results(first_results, folder):
    """The results collected year by year after the first big file."""
    newer = [pd.read_csv(path) for path in sorted((folder / 'results').glob('*.csv'))]
    return pd.concat([first_results, *newer], ignore_index=True) if newer else first_results


def read_years(folder, name):
    files = [pd.read_csv(path) for path in sorted((folder / 'entries').glob(f'{name}_*.csv'))]
    return pd.concat(files, ignore_index=True) if files else None


def save_entries(db, folder):
    """entries: one row per athlete and event, so a pair is two rows with the same country and entry number."""
    db.executescript('''
        CREATE TABLE entries(event_id INTEGER, wg_id INTEGER, country TEXT, lastname TEXT, firstname TEXT, discipline TEXT, gender TEXT,
            entry TEXT, qualification_group INTEGER, start INTEGER,
            PRIMARY KEY(event_id, discipline, gender, country, lastname, firstname));
        CREATE TABLE country_entries(event_id INTEGER, country TEXT, discipline TEXT, gender TEXT, entries INTEGER,
            PRIMARY KEY(event_id, country, discipline, gender));
        CREATE TABLE entry_files(event_id INTEGER, kind TEXT, title TEXT, url TEXT, read_on TEXT, PRIMARY KEY(event_id, kind));
        CREATE TABLE entry_changes(event_id INTEGER, seen_on TEXT, change TEXT, wg_id INTEGER, country TEXT, lastname TEXT,
            firstname TEXT, discipline TEXT, gender TEXT,
            PRIMARY KEY(event_id, seen_on, change, discipline, gender, country, lastname, firstname));
        CREATE TABLE calendar(event_id INTEGER PRIMARY KEY, start TEXT, end TEXT, title TEXT, city TEXT, host TEXT,
            definitive_deadline TEXT, nominative_deadline TEXT, last_changes TEXT);
    ''')
    tables = [('nominative', 'entries'), ('definitive', 'country_entries'), ('changes', 'entry_changes')]
    for name, table in tables:
        rows = read_years(folder, name)
        if rows is not None:
            rows.rename(columns={'group': 'qualification_group'}).to_sql(table, db, index=False, if_exists='append')
    for name, table in (('files', 'entry_files'), ('calendar', 'calendar')):
        path = folder / 'entries' / f'{name}.csv'
        if path.exists():
            pd.read_csv(path).to_sql(table, db, index=False, if_exists='append')
