"""Points of who earned a phase and was left out by the limit per country, decided by the owner on 22 December 2026."""
import json
from pathlib import Path

from database.read_rules import rule_json

PEDRO_FERREIRA, COTTBUS = '30376', 18306
SITE_DATA = Path(__file__).resolve().parent.parent / 'site/data/athletes.js'


def test_left_out_of_the_final_in_cottbus(db):
    """Eighth of the semifinal of October 2026, but Portugal already had its two finalists."""
    rows = db.execute('SELECT phase_missed, rank_before FROM left_out_by_country_limit WHERE wg_ids = ? AND event_id = ?',
                      (PEDRO_FERREIRA, COTTBUS)).fetchall()
    assert [tuple(row) for row in rows] == [('final', 8)]


def test_he_gets_the_points_of_the_last_place_of_the_final():
    rules = rule_json('power_ranking.json')
    assert rules['left_out_by_country_limit'] == 'last'
    last_of_the_final = rules['value_of_competition']['olympic_event']['WC'] * rules['percent_by_final_place'][-1] / 100
    # 2026: 15th at the Worlds, 5th at the Europeans, then the World Cups: 8th in a final, 18th and 23rd in a semifinal
    other_competitions = 190 + 275 + 120 + 48 + 33
    text = SITE_DATA.read_text(encoding='utf-8')
    ranking = json.loads(text[text.index('{'):text.rindex('}') + 1])['PK']['2026']['Men Individual']
    points = next(row[3] for row in ranking if row[0] == PEDRO_FERREIRA)
    assert points == other_competitions + last_of_the_final == 786
