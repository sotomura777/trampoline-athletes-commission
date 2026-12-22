"""A medal counts for the country represented on that day, decided by the owner on 22 December 2026."""
import sqlite3

import pytest

from stats import common, country_medals

INGRID_MAIOR, IANA_LEBEDEVA, RUSUDAN_KHOPERIA = 29820, 39939, 749
AIN_RESULTS = "SELECT DISTINCT wg_ids FROM event_results WHERE country = 'AIN' AND wg_ids NOT LIKE '%|%'"


def represented(db, wg_id, family, year, category):
    return db.execute('''SELECT p.country FROM represented p JOIN competitions c USING(competition_id)
        WHERE wg_id = ? AND family = ? AND year = ? AND category = ?''', (wg_id, family, year, category)).fetchone()[0]


@pytest.fixture(scope='module')
def countries(db):
    db.row_factory = sqlite3.Row
    shown = {*common.european_federations(), *country_medals.former_countries()}
    yield country_medals.collect(db, common.rule_json('country_medals.json'), shown)
    db.row_factory = None


def test_an_athlete_who_changed_country(db):
    """The case the owner saw: silver at the Pan American Championships of 2021 for Brazil, Portuguese today."""
    assert represented(db, INGRID_MAIOR, 'Continental Championships', 2021, 'Women Individual') == 'BRA'


def test_the_medal_leaves_the_country_of_today(countries):
    assert countries['POR']['total'] == {'gold': 35, 'silver': 59, 'bronze': 60}   # with the Europeans before 2016 and the teams
    assert 'BRA' not in countries


def test_neutral_athletes_count_for_their_country(db):
    neutral = {int(wg_ids) for wg_ids, in db.execute(AIN_RESULTS) if wg_ids}
    found = {country for wg_id, country in db.execute('SELECT DISTINCT wg_id, country FROM represented') if wg_id in neutral}
    assert found == {'BLR', 'RUS'}


def test_the_initials_of_the_russian_federation_are_russia(db):
    assert represented(db, IANA_LEBEDEVA, 'World Championships', 2021, 'Women Individual') == 'RUS'


def test_every_result_has_a_country(db):
    results = db.execute('SELECT COUNT(*) FROM results JOIN athletes USING(wg_id)').fetchone()[0]
    assert db.execute('SELECT COUNT(*) FROM represented WHERE country IS NOT NULL').fetchone()[0] == results


def test_the_soviet_union_has_a_line_of_its_own(db, countries):
    """The case the owner saw: gold of Rusudan Khoperia at the World Championships of 1988, today in the register of Georgia."""
    assert represented(db, RUSUDAN_KHOPERIA, 'World Championships', 1988, 'Women Individual') == 'URS'
    assert countries['URS']['name'] == 'Soviet Union'
    # 1986 to 1991: Khoperia, Polyarush, Moskalenko and Dogonadze, teams included
    assert countries['URS']['total'] == {'gold': 17, 'silver': 7, 'bronze': 1}


def test_nobody_represented_the_soviet_union_after_it_ended(db):
    last = db.execute("SELECT MAX(year) FROM represented JOIN competitions USING(competition_id) WHERE country = 'URS'").fetchone()[0]
    assert last <= 1991
