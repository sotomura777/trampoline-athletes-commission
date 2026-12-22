"""The leaders of the season: real cases of 2026, and what must not lead."""
import sqlite3

import pytest

from stats import leaders


@pytest.fixture(scope='module')
def lists(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield leaders.collect(connection)
    connection.close()


def first(lists, scope, discipline, gender, mark):
    line = next(one for one in lists[scope][discipline][gender] if one['mark'] == mark)['lines'][0]
    return ' & '.join(athlete['name'] for athlete in line['athletes']), line['value'], line['city']


@pytest.mark.parametrize('scope, discipline, gender, mark, expected', [
    ('europe', 'TRA', 'Men', 'difficulty', ('Gabriel Albuquerque', 24.3, 'Nanjing')),
    ('europe', 'TRA', 'Women', 'total', ('Iana Lebedeva', 59.35, 'Nanjing')),
    ('europe', 'TUM', 'Men', 'difficulty', ('Mikhail Malkin', 13.7, 'Coimbra')),
    ('europe', 'SYN', 'Men', 'synchronisation', ('Diogo Abreu & Pedro Ferreira', 19.36, 'Nanjing')),
    ('world', 'TRA', 'Men', 'total', ('Zisai Wang', 67.17, 'Arosa')),
])
def test_who_leads(lists, scope, discipline, gender, mark, expected):
    assert first(lists, scope, discipline, gender, mark) == expected


def test_small_and_regional_competitions_do_not_count(lists):
    events = {line['event'] for genders in lists['world'].values() for boards in genders.values()
              for board in boards for line in board['lines']}
    left_out = ('Loulé', 'Cascais', 'Scalabis', 'Friendship', 'Dutch', 'South American', 'Suramericanos')
    assert not [event for event in events if any(word in event for word in left_out)]


def test_places_and_bars_follow_the_marks(lists):
    for genders in lists['europe'].values():
        for boards in genders.values():
            for board in boards:
                values = [line['value'] for line in board['lines']]
                assert values == sorted(values, reverse=True)
                assert board['lines'][0]['place'] == 1
                assert board['lines'][0]['bar'] == leaders.BAR
