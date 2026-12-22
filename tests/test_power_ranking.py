"""Decided by the owner on 22 December 2026: the points of who earned a phase and was left out by the limit per country,
the value of the Pan American Games, only the best three World Cups and the best continental result, and a bonus for who wins."""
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
    # 2026: 15th at the Worlds, 5th at the Europeans, then the best three World Cups: 8th in a final
    # and 18th in a semifinal, besides the one of Cottbus; the 23rd place (33 points) does not count
    other_competitions = 190 + 275 + 120 + 48
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    ranking = power_ranking.season(connection, 2026)['Men Individual']
    points = next(points for members, _, _, points in ranking if members == PEDRO_FERREIRA)
    assert points == other_competitions + last_of_the_final == 753


def test_pan_american_games_are_worth_the_same_as_the_european_games(db):
    for name in ('XIX Pan American Games Santiago 2023', '3rd European Games'):
        assert power_ranking.competition_code(name) == 'G'


def women_and_men(db, year):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    ranking = power_ranking.season(connection, year)
    return [[(names, points) for _, names, _, points in ranking[event]] for event in ('Women Individual', 'Men Individual')]


def test_the_world_champion_of_2023_is_ahead_of_who_competed_more(db):
    women, _ = women_and_men(db, 2023)
    assert women[:4] == [('ZHU Xueying', 2140), ('PAGE Bryony', 1962), ('HU Yicheng', 1720), ('GOMES Camilla', 1520)]


def test_the_world_champions_of_2026_lead(db):
    women, men = women_and_men(db, 2026)
    assert women[0] == ('ZHU Xueying', 1850)
    assert men[:2] == [('LITVINOVICH Ivan', 2615), ('WANG Zisai', 2170)]


def test_pan_american_championship_of_2023_has_the_name_in_the_singular():
    assert power_ranking.competition_code('2023 Senior Pan American Championship') == 'C'


def test_one_more_result_never_takes_points_away():
    season = [('W', 1000), ('WC', 300), ('WC', 240), ('WC', 72), ('G', 320)]
    assert power_ranking.counted(season) == 1932
    assert power_ranking.counted([*season, ('WC', 60), ('C', 150)]) == 1932
    assert power_ranking.counted([*season, ('WC', 210)]) == 2070
