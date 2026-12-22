"""Records are divided only by the code changes that affect each mark (owner, 22/12/2026)."""
from database.read_rules import rule_json, rule_rows
from database.record_periods import PERIODS, compulsory_names, in_words, period_of


def test_time_of_flight_is_not_divided_by_changes_of_other_marks():
    assert {period_of('TRA', 'Men', 'time_of_flight', year) for year in (2011, 2016, 2018, 2024, 2026)} == {'2011-'}


def test_difficulty_of_trampoline_restarts_with_the_bonuses_of_2025():
    assert period_of('TRA', 'Women', 'difficulty', 2016) == period_of('TRA', 'Women', 'difficulty', 2024) == '2013-2024'
    assert period_of('TRA', 'Women', 'difficulty', 2026) == '2025-'


def test_new_bonus_of_tumbling_is_only_for_men():
    assert period_of('TUM', 'Men', 'difficulty', 2026) == '2025-'
    assert period_of('TUM', 'Women', 'difficulty', 2026) == '2017-'


def test_compulsory_routine_is_apart_and_divided_by_its_difficulty_elements():
    assert compulsory_names() == {'2011-2016': '2 difficulty elements', '2017-2021': '4 difficulty elements'}
    for mark in ('total', 'execution', 'difficulty', 'time_of_flight'):
        assert period_of('TRA', 'Women', mark, 2016, compulsory=True) == '2011-2016'
    assert period_of('TRA', 'Men', 'time_of_flight', 2018, compulsory=True) == '2017-2021'
    assert period_of('TRA', 'Men', 'time_of_flight', 2022, compulsory=True) is None


def test_periods_do_not_overlap():
    for periods in PERIODS.values():
        assert all(last and last < following[0] for (_, last, _), following in zip(periods, periods[1:]))


def test_words():
    assert (in_words('2017-2024'), in_words('2025-')) == ('2017–2024', 'since 2025')


def test_an_era_begins_only_with_a_change_of_its_discipline():
    groups = {}
    for row in rule_rows('eras.csv'):
        groups.setdefault(row['group'], []).append(int(row['from_year']))
    assert groups == {
        'TRA': [1964, 2000, 2011, 2017, 2022, 2025], 'DMT': [1976, 2001, 2005, 2022], 'TUM': [1965, 2001, 2017, 2022, 2025],
    }


def test_order_of_medals():
    order = rule_json('medal_order.json')
    assert order['olympic_event'] == ['OG', 'W', 'WG', 'E1', 'OQ', 'E', 'G', 'WC', 'C']
    assert order['other_events'] == ['WG', 'W', 'E', 'G', 'WC', 'C']
