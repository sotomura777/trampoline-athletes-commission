"""Personal bests and national records of the athlete and country pages, as published in site/data/athletes.js."""
import json
from pathlib import Path

GABRIEL_ALBUQUERQUE = 68540
SCORE = 0


def published():
    text = (Path(__file__).parent.parent / 'site/data/athletes.js').read_text(encoding='utf-8')
    return json.loads(text[text.index('{'):text.rindex('}') + 1])


def test_interrupted_routines_of_the_world_cups_are_left_out():
    """18.99 of Ricardo Santos in 2024 is a routine that stopped."""
    assert all(row[4] != 18.99 for rows in published()['PB'].values() for row in rows if row[:1] + row[3:4] == ['TRA', SCORE])


def test_world_cup_qualification_counts_for_the_best_score():
    """65.90 in the qualification of Coimbra 2026 is above 64.69 of the World Championships 2025."""
    data = published()
    name = next(row[1] for row in data['A'] if row[0] == GABRIEL_ALBUQUERQUE)
    assert name == 'Gabriel Albuquerque'
    own = [row for row in data['PB'][str(GABRIEL_ALBUQUERQUE)] if row[:4] == ['TRA', '2025-', 0, SCORE]]
    assert [row[4] for row in own] == [65.9]
    national = [row for row in data['NR']['POR'] if row[:5] == ['TRA', 'M', '2025-', 0, SCORE]]
    assert [(row[5], row[6]) for row in national] == [(65.9, GABRIEL_ALBUQUERQUE)]
