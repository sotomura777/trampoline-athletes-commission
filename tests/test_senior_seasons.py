"""A season is a year with a major senior competition: decided by the owner on 22 December 2026."""
import sqlite3

import pytest

from stats import senior_seasons

DIOGO_GANCHINHO = 18104
SILVIA_SAIOTE = 21672
NICOLE_PACHECO = 'PACHECO', 'Nicole'
LOGAN_DOOLEY = 22594
TAKAYUKI_KAWANISHI = 20629


@pytest.fixture(scope='module')
def database(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()


@pytest.fixture(scope='module')
def athletes(database):
    return senior_seasons.collect(database)


def test_every_year_with_a_major_competition_counts(athletes):
    assert athletes[DIOGO_GANCHINHO] == {'seasons': 17, 'first': 2005, 'last': 2021}


def test_the_years_without_one_do_not_count(athletes, database):
    """Sílvia Saiote has nothing in 2016 and 2020. Nicole Pacheco stopped after 2009 and came back in 2017."""
    assert athletes[SILVIA_SAIOTE] == {'seasons': 15, 'first': 2005, 'last': 2021}
    wg_id = database.execute('SELECT wg_id FROM athletes WHERE lastname = ? AND firstname = ?', NICOLE_PACHECO).fetchone()[0]
    assert athletes[wg_id] == {'seasons': 7, 'first': 2005, 'last': 2018}


def test_junior_regional_and_test_competitions_make_no_season(athletes, database):
    """Logan Dooley was at the test event of London in 2012 and nowhere else that year."""
    years = {year for wg_id, year in senior_seasons.in_official_results(database) if wg_id == LOGAN_DOOLEY}
    assert 2012 not in years and athletes[LOGAN_DOOLEY]['seasons'] == len(years)
    only_others = {row[0] for row in database.execute("""SELECT wg_id FROM results JOIN competitions USING (competition_id)
        GROUP BY wg_id HAVING SUM(level = 'senior') = 0""")}
    assert only_others and not only_others & set(athletes)


def test_a_world_cup_final_that_is_only_in_the_books_counts(athletes):
    """Takayuki Kawanishi: 2001, 2003 and 2006 in the official results, and the World Cup Final of 2004."""
    assert athletes[TAKAYUKI_KAWANISHI]['seasons'] == 4


def test_never_more_seasons_than_years(athletes):
    assert all(1 <= own['seasons'] <= own['last'] - own['first'] + 1 for own in athletes.values())
