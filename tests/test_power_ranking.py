"""Points of who earned a phase and was left out by the limit per country, decided by the owner on 22 December 2026."""
import sqlite3

from database.read_rules import rule_json
from stats import power_ranking

PEDRO_FERREIRA, COTTBUS = '30376', 18306


def test_left_out_of_the_final_in_cottbus(db):
    """Eighth of the semifinal of October 2026, but Portugal already had its two finalists."""
    rows = db.execute('SELECT phase_missed, rank_before FROM left_out_by_country_limit WHERE wg_ids = ? AND event_id = ?',
                      (PEDRO_FERREIRA, COTTBUS)).fetchall()
    assert [tuple(row) for row in rows] == [('final', 8)]


def test_he_gets_the_points_of_the_last_place_of_the_final(db):
    rules = rule_json('power_ranking.json')
    assert rules['left_out_by_country_limit'] == 'last'
    last_of_the_final = rules['value_of_competition']['olympic_event']['WC'] * rules['percent_by_final_place'][-1] / 100
    # 2026: 15th at the Worlds, 5th at the Europeans, then the World Cups: 8th in a final, 18th and 23rd in a semifinal
    other_competitions = 190 + 275 + 120 + 48 + 33
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    ranking = power_ranking.season(connection, 2026)['Men Individual']
    points = next(points for members, _, _, points in ranking if members == PEDRO_FERREIRA)
    assert points == other_competitions + last_of_the_final == 786
