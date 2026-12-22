"""The calendar of the coming and past seasons, and the numbers of the page about the data."""
import json
import sqlite3

import pytest

from database.data.wg_events import next_competitions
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


def official_event(number, start='2027-05-28', title='World Cup (Qualifying OG LA28)', status='approved'):
    return {'id': number, 'startevent': start, 'endevent': start, 'title': title, 'status': status, 'hasresults': False,
            'city': {'name': 'BAKU', 'country': {'code': 'AZE'}}, 'disciplines': [{'code': 'TUM'}, {'code': 'TRA'}]}


def test_an_olympic_qualifier_says_so(monkeypatch, tmp_path):
    folder = tmp_path / 'database/data/wg_events'
    folder.mkdir(parents=True)
    (folder / 'calendar.json').write_text(json.dumps({'data': [official_event(1), official_event(2, title='World Cup')]}), encoding='utf-8')
    monkeypatch.setattr(common, 'ROOT', tmp_path)
    first, second = calendar.to_come()
    assert (first['name'], first['city'], first['olympic_qualifier'], first['disciplines']) == ('World Cup', 'Baku', True, ['TRA', 'TUM'])
    assert not second['olympic_qualifier']


def test_the_daily_calendar_keeps_only_what_will_take_place():
    found = [official_event(3, start='2027-10-01'), official_event(1), official_event(2, status='canceled')]
    kept = next_competitions.chosen(found)
    assert [event['id'] for event in kept] == [1, 3]
    assert 'hasresults' not in kept[0]


def test_the_daily_calendar_says_what_changed():
    before = next_competitions.chosen([official_event(1), official_event(2)])
    after = next_competitions.chosen([official_event(1, start='2027-05-29'), official_event(3)])
    lines = next_competitions.changes(before, after)
    assert [line.split(':')[0] for line in lines] == ['New', 'Changed', 'Gone']
    assert next_competitions.changes(before, before) == []


def test_an_answer_without_most_competitions_is_refused():
    before = next_competitions.chosen([official_event(number) for number in range(9)])
    next_competitions.check(before, before[1:])
    for broken in (before[4:], []):
        with pytest.raises(SystemExit):
            next_competitions.check(before, broken)


def test_predictions_are_only_for_their_season():
    season = common.rule_json('predictions.json')['season']
    contests = json.loads((common.ROOT / 'worker/contests.json').read_text(encoding='utf-8'))['contests']
    assert all(contest['lock'].startswith(str(season)) for contest in contests.values())


def test_every_routine_has_a_place_in_the_chart(connection):
    routines, = connection.execute('SELECT COUNT(*) FROM exercises').fetchone()
    assert sum(kind['routines'] for kind in about_data.by_kind(connection)) == routines
