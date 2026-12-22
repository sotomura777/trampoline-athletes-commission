"""What every statistic shares: the database, the rule files and the way to write a data file."""
import json
import sqlite3
from pathlib import Path

from database.read_rules import european_federations, is_regional, rule_json, rule_rows  # noqa: F401 (used by every statistic)

ROOT = Path(__file__).resolve().parent.parent
SITE_DATA = ROOT / 'site' / 'data'


def database():
    connection = sqlite3.connect(ROOT / 'database' / 'trampoline.sqlite')
    connection.row_factory = sqlite3.Row
    return connection


def write_site_data(name, content):
    path = SITE_DATA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    return f'{path.relative_to(ROOT)} {path.stat().st_size} bytes'


FULL_ROUTINE = rule_json('full_routine.json')


SMALL = rule_json('small_competitions.json')


def competitions_of(db, event_types):
    """{(event, city)} of the competitions of these types."""
    marks = ','.join('?' * len(event_types))
    return {tuple(row) for row in db.execute(f'SELECT DISTINCT event, city FROM exercises WHERE event_type IN ({marks})', event_types)}


def small_competitions(db):
    """{(event, city)} of the competitions that are not major: no statistic uses them, and a best mark made there says so."""
    return competitions_of(db, SMALL['event_types'])


def can_be_a_record(row, mark):
    """False for the execution, flight and displacement of a voluntary routine much easier than a full one."""
    if row[mark] is None:
        return False
    if mark not in FULL_ROUTINE['marks'] or row['compulsory'] or row['difficulty'] is None:
        return True
    return row['difficulty'] >= FULL_ROUTINE['lowest_difficulty'].get(row['discipline'], 0)


def display_name(row):
    last = ' '.join(word.title() if word.isupper() else word for word in row['lastname'].split())
    return f"{row['firstname'] or ''} {last}".strip()


def result_name(gymnast):
    """'DA SILVA Rui', as printed in the official results, becomes 'Rui Da Silva'."""
    words = gymnast.split()
    capitals = next((at for at, word in enumerate(words) if not word.isupper()), len(words))
    capitals = max(1, min(capitals, len(words) - 1))
    return ' '.join(words[capitals:] + [word.title() for word in words[:capitals]])


def athletes_with_page(db):
    """The page of an athlete is made of official results: the few without any have no page, so nothing links to them."""
    return {row['wg_id'] for row in db.execute('SELECT DISTINCT wg_id FROM results')}
