"""Files that keep their name after a change must never be used from an old copy without asking the server.

On 22 December 2026 the owner opened /calendar minutes after a publication and it was empty: the new
calendar.js had been joined to a copy of world/scope.js that the browser was holding from before.
"""
from pathlib import Path

HEADERS = Path(__file__).parent.parent / 'site' / '_headers'
SAME_NAME = ('/assets/css/*', '/assets/js/*', '/data/*')


def cache_rules():
    rules, address = {}, None
    for line in HEADERS.read_text().splitlines():
        if line.startswith('/'):
            address = line.strip()
        elif line.strip().startswith('Cache-Control:'):
            rules[address] = line.split(':', 1)[1].strip()
    return rules


def test_the_browser_always_asks_for_files_that_keep_their_name():
    rules = cache_rules()
    for address in SAME_NAME:
        assert rules[address] == 'public, max-age=0, must-revalidate', address
