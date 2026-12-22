"""The sport in numbers: the values the owner approved in the first charts, and what cannot be compared."""
import sqlite3

import pytest

from stats import sport_numbers


@pytest.fixture(scope='module')
def content(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield sport_numbers.collect(connection)
    connection.close()


def chart_of(content, scope, discipline, name):
    numbers = content[scope]['disciplines'][discipline]
    return next(chart for chart in numbers['evolution'] + numbers['scores'] if chart['name'] == name)


def value(content, scope, discipline, name, gender, year):
    chart = chart_of(content, scope, discipline, name)
    return chart[gender][chart['years'].index(year)]


@pytest.mark.parametrize('discipline, name, gender, year, expected', [
    ('TRA', 'athletes', 'Men', 2016, 74),
    ('TRA', 'athletes', 'Women', 2026, 47),
    ('TRA', 'difficulty', 'Men', 2016, 16.56),
    ('TRA', 'difficulty', 'Men', 2026, 18.76),
    ('TRA', 'difficulty', 'Women', 2018, 13.84),
    ('TRA', 'time_of_flight', 'Men', 2018, 17.48),
    ('TRA', 'time_of_flight', 'Women', 2024, 15.36),
    ('DMT', 'athletes', 'Men', 2024, 27),
    ('TUM', 'athletes', 'Women', 2022, 27),
])
def test_values_of_the_approved_charts(content, discipline, name, gender, year, expected):
    assert value(content, 'europeans', discipline, name, gender, year) == expected


def test_the_line_breaks_when_execution_changes_scale(content):
    chart = chart_of(content, 'europeans', 'TRA', 'execution')
    assert [[chart['years'][place] for place in part] for part in chart['parts']] == [[2012, 2014, 2016], [2018, 2021, 2022, 2024, 2026]]


def test_time_of_flight_starts_when_it_enters_the_score(content):
    assert chart_of(content, 'worlds', 'TRA', 'time_of_flight')['years'][0] == 2011


def test_neutral_athletes_are_not_a_country():
    athletes = {1: [{'country': 'POR'}], 2: [{'country': 'AIN'}]}
    assert sport_numbers.countries_of(athletes) == {'POR'}


def test_a_neutral_athlete_counts_for_the_country_of_the_profile(content):
    shown = [one['country'] for scope in content.values() for numbers in scope['disciplines'].values()
             for gender in ('Women', 'Men') for one in numbers['top'][gender]]
    assert not set(shown) & {'AIN', 'ANA', 'RGF'}


def test_no_average_when_one_mark_is_missing():
    athletes = {place: [{'place': place, 'score': 50, 'difficulty': None if place == 3 else 10}] for place in range(1, 9)}
    assert sport_numbers.average(athletes, 'difficulty') is None


def test_with_several_competitions_in_a_year_an_athlete_counts_once():
    athletes = {'a': [{'score': 50}, {'score': 60}], 'b': [{'score': 55}]}
    sport_numbers.place_by_best_score(athletes)
    assert [routine['place'] for routine in athletes['a']] == [1, 1] and athletes['b'][0]['place'] == 2


def test_only_trampoline_is_olympic(content):
    assert list(content['olympics']['disciplines']) == ['TRA']
