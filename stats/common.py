"""What every statistic shares: the database, the rule files and the way to write a data file."""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / 'database' / 'rules'
SITE_DATA = ROOT / 'site' / 'data'


def database():
    connection = sqlite3.connect(ROOT / 'database' / 'trampoline.sqlite')
    connection.row_factory = sqlite3.Row
    return connection


def rule_rows(name):
    with open(RULES / name, encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def rule_json(name):
    return json.loads((RULES / name).read_text(encoding='utf-8'))


def european_federations():
    return {row['country_code'] for row in rule_rows('european_federations.csv')}


def write_site_data(name, content):
    path = SITE_DATA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    return f'{path.relative_to(ROOT)} {path.stat().st_size} bytes'
