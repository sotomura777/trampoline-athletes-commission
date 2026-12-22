"""The rules the owner decided, checked in the files where they are kept."""
from database.read_rules import european_federations, rule_json, rule_rows, world_cup_points


def order_of(values):
    return sorted(values, key=values.get, reverse=True)


def test_importance_of_competitions_in_the_power_ranking():
    values = rule_json('power_ranking.json')['value_of_competition']
    assert order_of(values['olympic_event']) == ['OG', 'W', 'OQ', 'E', 'G', 'WC', 'C']
    assert order_of(values['other_events']) == ['WG', 'W', 'E', 'G', 'WC', 'C']


def test_european_champion_is_above_an_olympic_qualifying_world_cup():
    rules = rule_json('power_ranking.json')
    winner = rules['value_for_the_winner']['olympic_event']
    assert winner['OQ'] < winner['E'] < winner['W'] < winner['OG']


def test_winning_is_worth_more_and_keeps_the_order_of_the_competitions():
    rules = rule_json('power_ranking.json')
    for ladder, values in rules['value_of_competition'].items():
        winner = rules['value_for_the_winner'][ladder]
        assert all(winner[code] > values[code] for code in winner)
        assert winner['WC'] < values['G'] and winner['E'] < values['W'] * rules['percent_by_final_place'][1] / 100


def test_every_competition_of_the_power_ranking_has_a_name():
    names = {row['code'] for row in rule_rows('competition_names.csv')}
    values = rule_json('power_ranking.json')['value_of_competition']
    assert names == set(values['olympic_event']) | set(values['other_events'])


def test_a_better_place_never_gives_fewer_points():
    points = world_cup_points()
    assert (points[1], points[8], points[9], points[30], len(points)) == (60, 25, 22, 1, 30)
    assert list(points.values()) == sorted(points.values(), reverse=True)
    percent = rule_json('power_ranking.json')['percent_by_final_place']
    assert percent == sorted(percent, reverse=True)


def test_a_cycle_ends_on_the_closing_day_of_the_games(db):
    worlds_2021 = db.execute(
        "select distinct olympic_cycle from major_routines where date between '2021-11-01' and '2021-12-31'").fetchall()
    assert worlds_2021 == [('2021-2024',)]


def test_european_federations():
    federations = european_federations()
    assert len(federations) == 52
    assert {'POR', 'AIN'} <= federations and 'CHN' not in federations
