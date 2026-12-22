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
