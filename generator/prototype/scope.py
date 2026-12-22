"""The buttons that choose the kind of competition, above the lists of the whole world (owner, 22 December 2026).

The kinds are in database/rules/major_competitions.json. Read by site/assets/js/world/scope.js.
"""
import json
from pathlib import Path

RULES = json.loads((Path(__file__).resolve().parents[2] / 'database/rules/major_competitions.json').read_text(encoding='utf-8'))


def buttons(kinds):
    """The first one is chosen."""
    return ''.join(f'<button type="button" class="chip2{"" if place else " on"}" data-scope="{kind["id"]}" '
                   f'aria-pressed="{"false" if place else "true"}">{kind["name"]}</button>' for place, kind in enumerate(kinds))


CHOICE = (f'<div class="filt scope" role="group" aria-label="Kind of competition">{buttons([RULES["all"], *RULES["kinds"]])}</div>')
