"""Builds the database once from the source files, in a temporary folder, for every test that needs it."""
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT)]


@pytest.fixture(scope='session')
def db(tmp_path_factory):
    folder = tmp_path_factory.mktemp('build') / 'database'
    shutil.copytree(ROOT / 'database', folder, ignore=shutil.ignore_patterns('*.sqlite'))
    subprocess.run([sys.executable, str(folder / 'build_db.py')], check=True)
    connection = sqlite3.connect(folder / 'trampoline.sqlite')
    yield connection
    connection.close()
