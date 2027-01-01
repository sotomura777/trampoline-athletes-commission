"""The All-Europe Teams of 2026, chosen by the points of the power ranking (owner, 1 January 2027)."""
import sqlite3

import pytest

from stats import all_europe, common, power_ranking


@pytest.fixture(scope='module')
def connection(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()


@pytest.fixture(scope='module')
def teams(connection):
    return all_europe.collect(connection)


def place(team, code, gender):
    return next(place for discipline in team['disciplines'] if discipline['code'] == code
                for place in discipline['places'] if place['gender'] == gender)


def names(found):
    return [f"{athlete['first']} {athlete['last']}" for athlete in found['athletes']]


def test_men_of_individual_trampoline(teams):
    first, second = (place(team, 'TRA', 'Men') for team in teams)
    assert (names(first), first['points']) == (['Ivan Litvinovich'], 2615)
    assert first['honours'] == ['World champion', 'European champion', '2 World Cup podiums']
    assert (names(second), second['points']) == (['Gabriel Albuquerque'], 1615)


def test_men_of_tumbling(teams):
    assert names(place(teams[0], 'TUM', 'Men')) == ['Vasco Peso']
    assert place(teams[0], 'TUM', 'Men')['honours'][:2] == ['World champion', 'European champion']


def test_a_place_in_synchronised_belongs_to_a_pair(teams):
    for team in teams:
        for gender in ('Women', 'Men', 'Mixed'):
            assert len(place(team, 'SYN', gender)['athletes']) == 2


def test_the_teams_follow_the_ranking_and_are_european(connection, teams):
    europe = common.european_federations()
    ranking = power_ranking.season(connection, all_europe.RULES['season'], europe)
    for discipline in all_europe.RULES['disciplines']:
        for gender, category in discipline['places'].items():
            best = [place(team, discipline['code'], gender) for team in teams]
            assert [one['points'] for one in best] == [row[3] for row in ranking[category][:len(teams)]]
            assert all(one['country'] in europe for one in best)


def test_wins_are_told_with_the_podiums():
    assert all_europe.honours([('WC', 1), ('OQ', 3), ('W', 5)]) == ['2 World Cup podiums (1 win)']
    assert all_europe.honours([('WC', 1)]) == ['1 World Cup win']
    assert all_europe.honours([('W', 4)]) == []
