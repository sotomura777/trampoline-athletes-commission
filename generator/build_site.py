"""Builds the whole site: database, statistics, the prototype pages, then site/.

    python3 generator/build_site.py

Everything it reads is in this repository. Intermediate pages go to generator/work/, which is not committed.
"""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROTOTYPE = REPO / 'generator/prototype'
WORK = REPO / 'generator/work'
QUALIFICATION = REPO / 'database/stats/europeans_seniors_qualification_2016-2026.csv'
SCORE_COLUMNS = {'E': 'E', 'T': 'ToF', 'D': 'D', 'H': 'HD', 'pen': 'penalty', 'total': 'routine_total'}


def qualification_by_athlete(rows):
    """The charts of the Statistics page read one entry per athlete, with the list of routines."""
    athletes = {}
    for row in rows:
        key = (row['year'], row['apparatus'], row['gender'], row['athlete'], row['noc'], row['q_rank'])
        athlete = athletes.setdefault(key, {
            'year': int(row['year']), 'disc': row['apparatus'], 'gender': row['gender'], 'rank': int(row['q_rank']),
            'name': row['athlete'], 'noc': row['noc'], 'routines': [],
        })
        if row['routine_total']:
            athlete['routines'].append({key: float(row[column]) if row[column] else None for key, column in SCORE_COLUMNS.items()})
    return list(athletes.values())


def run(script, *arguments):
    subprocess.run([sys.executable, str(script), *map(str, arguments)], cwd=REPO, check=True)


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir()
    with QUALIFICATION.open(encoding='utf-8', newline='') as file:
        (WORK / 'rows.json').write_text(json.dumps(qualification_by_athlete(csv.DictReader(file))), encoding='utf-8')
    run(REPO / 'database/build_db.py')
    subprocess.run([sys.executable, '-m', 'stats'], cwd=REPO, check=True)
    run(PROTOTYPE / 'site_full.py')
    run(REPO / 'tools/split_site.py', WORK / 'index-v4.html')


if __name__ == '__main__':
    main()
