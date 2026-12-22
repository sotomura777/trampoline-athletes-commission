"""Builds the whole site: database, statistics, the prototype pages, then site/.

    python3 generator/build_site.py

Everything it reads is in this repository. Intermediate pages go to generator/work/, which is not committed.
"""
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROTOTYPE = REPO / 'generator/prototype'
WORK = REPO / 'generator/work'


def run(script, *arguments):
    subprocess.run([sys.executable, str(script), *map(str, arguments)], cwd=REPO, check=True)


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir()
    run(REPO / 'database/build_db.py')
    subprocess.run([sys.executable, '-m', 'stats'], cwd=REPO, check=True)
    run(PROTOTYPE / 'site_full.py')
    run(REPO / 'tools/split_site.py', WORK / 'index-v4.html')


if __name__ == '__main__':
    main()
