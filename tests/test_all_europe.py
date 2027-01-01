"""The All-Europe Teams of 2026: five places per team, discipline and sex (owner, 1 January 2027), in the order of the power ranking."""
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


def places(team, code, gender):
    return next(event['places'] for discipline in team['disciplines'] if discipline['code'] == code
                for event in discipline['events'] if event['gender'] == gender)


def last_names(found):
    return [place['athletes'][0]['last'] for place in found]


def test_five_men_of_individual_trampoline_in_each_team(teams):
    first, second = (places(team, 'TRA', 'Men') for team in teams)
    assert last_names(first) == ['Litvinovich', 'Albuquerque', 'Builou', 'Kozlov', 'Yaskevich']
    assert last_names(second) == ['Mahsudov', 'Perzamanos', 'Ferreira', 'Morante', 'Gouzou']
    assert first[0]['points'] == 2615
    assert first[0]['honours'] == ['World champion', 'European champion', '2 World Cup podiums']


def test_every_event_has_five_places_and_synchronised_has_pairs(teams):
    for team in teams:
        for discipline in team['disciplines']:
            for event in discipline['events']:
                assert len(event['places']) == 5
                members = 2 if discipline['code'] == 'SYN' else 1
                assert all(len(place['athletes']) == members for place in event['places'])


def test_the_names_follow_the_ranking_and_are_european(connection, teams):
    europe = common.european_federations()
    ranking = power_ranking.season(connection, all_europe.RULES['season'], europe)
    for discipline in all_europe.RULES['disciplines']:
        for gender, category in discipline['events'].items():
            best = [place for team in teams for place in places(team, discipline['code'], gender)]
            assert [place['points'] for place in best] == [row[3] for row in ranking[category][:len(best)]]
            assert all(place['country'] in europe for place in best)


def test_wins_are_told_with_the_podiums():
    assert all_europe.honours([('WC', 1), ('OQ', 3), ('W', 5)]) == ['2 World Cup podiums (1 win)']
    assert all_europe.honours([('WC', 1)]) == ['1 World Cup win']
    assert all_europe.honours([('W', 4)]) == []
