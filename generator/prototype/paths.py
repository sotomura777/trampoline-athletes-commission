"""Where the generator reads from and writes to. Every path starts at the repository, so it builds on any machine."""
import sys
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[2]) + '/'
PROTO = REPO + 'generator/prototype/'
INPUTS = PROTO + 'inputs/'
DATABASE = REPO + 'database/'
DATA = DATABASE + 'data/'
LOGO = REPO + 'assets/logo/svg/'
WORK = REPO + 'generator/work/'     # intermediate pages, never committed

sys.path.append(DATABASE)           # so every script can use read_rules, the decisions kept in database/rules/
