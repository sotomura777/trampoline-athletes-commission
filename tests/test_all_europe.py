"""The All-Europe Teams of 2026: the nominees of the vote, in the order of the power ranking (owner, 1 January 2027)."""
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
def disciplines(connection):
    return all_europe.collect(connection)


def nominees(disciplines, event_id):
    return next(event['nominees'] for discipline in disciplines for event in discipline['events'] if event['id'] == event_id)


def test_the_first_men_of_individual_trampoline(disciplines):
    men = nominees(disciplines, 'Men Individual')
    assert [one['athletes'][0]['last'] for one in men[:10]] == [
        'Litvinovich', 'Albuquerque', 'Builou', 'Kozlov', 'Yaskevich', 'Mahsudov', 'Perzamanos', 'Ferreira', 'Morante', 'Gouzou']
    assert (men[0]['id'], men[0]['points']) == ('67041', 2615)
    assert men[0]['honours'] == ['World champion', 'European champion', '2 World Cup podiums']


def test_every_event_has_more_nominees_than_places_and_synchronised_has_pairs(disciplines):
    places = all_europe.RULES['athletes_per_team'] * len(all_europe.RULES['teams'])
    for discipline in disciplines:
        for event in discipline['events']:
            ids = [one['id'] for one in event['nominees']]
            assert len(ids) == len(set(ids)) > places
            members = 2 if discipline['code'] == 'SYN' else 1
            assert all(len(one['athletes']) == members for one in event['nominees'])


def test_who_has_the_points_of_the_last_nominee_is_a_nominee_too():
    limit = all_europe.RULES['nominees_per_event']
    ranking = [('1', 'name', 'POR', points) for points in range(100, 100 - limit, -1)]
    tied = ('2', 'name', 'POR', ranking[-1][3])
    assert all_europe.best_of([*ranking, tied, ('3', 'name', 'POR', 1)]) == [*ranking, tied]


def test_the_nominees_follow_the_ranking_and_are_european(connection, disciplines):
    europe = common.european_federations()
    ranking = power_ranking.season(connection, all_europe.RULES['season'], europe)
    for discipline in disciplines:
        for event in discipline['events']:
            found = event['nominees']
            assert [one['points'] for one in found] == [row[3] for row in ranking[event['id']][:len(found)]]
            assert all(one['country'] in europe for one in found)


def test_wins_are_told_with_the_podiums():
    assert all_europe.honours([('WC', 1), ('OQ', 3), ('W', 5)]) == ['2 World Cup podiums (1 win)']
    assert all_europe.honours([('WC', 1)]) == ['1 World Cup win']
    assert all_europe.honours([('W', 4)]) == []
