"""The calendar of the coming and past seasons, and the numbers of the page about the data."""
import json
import sqlite3

import pytest

from stats import about_data, calendar, common


@pytest.fixture(scope='module')
def connection(db):
    own = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    own.row_factory = sqlite3.Row
    yield own
    own.close()


@pytest.fixture(scope='module')
def competitions(connection):
    return calendar.every_competition(connection)


def test_the_worlds_of_2026_have_dates_and_place(competitions):
    worlds = next(one for one in competitions if one['event_id'] == 18189)
    assert (worlds['start'], worlds['end'], worlds['city'], worlds['country']) == ('2026-11-04', '2026-11-08', 'Nanjing', 'CHN')
    assert calendar.group_of(worlds) == 'Seniors' and not worlds['smaller']


def test_a_competition_enters_once(competitions):
    numbers = [one['event_id'] for one in competitions if one['event_id']]
    assert len(numbers) == len(set(numbers))


def test_other_gymnastics_are_not_in_the_calendar(competitions):
    """An athlete with a result in aerobics put that competition in the old calendar."""
    assert not [one['name'] for one in competitions if any(word in one['name'] for word in ('Aerobic', 'Acrobatic', 'Artistic', 'Parkour'))]


def test_smaller_competitions_say_so(competitions):
    assert all(one['smaller'] for one in competitions if 'Loul' in one['name'] and 'World Cup' not in one['name'])


def test_the_olympic_qualifiers_of_2027():
    qualifiers = [one['city'] for one in calendar.to_come() if one['olympic_qualifier'] and one['start'].startswith('2027')]
    assert qualifiers == ['Baku', 'Metz', 'Riccione']


def test_predictions_are_only_for_their_season():
    season = common.rule_json('predictions.json')['season']
    contests = json.loads((common.ROOT / 'worker/contests.json').read_text(encoding='utf-8'))['contests']
    assert all(contest['lock'].startswith(str(season)) for contest in contests.values())


def test_every_routine_has_a_place_in_the_chart(connection):
    routines, = connection.execute('SELECT COUNT(*) FROM exercises').fetchone()
    assert sum(kind['routines'] for kind in about_data.by_kind(connection)) == routines
