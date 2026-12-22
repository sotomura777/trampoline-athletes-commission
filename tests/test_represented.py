"""A medal counts for the country represented on that day, decided by the owner on 22 December 2026."""
import sqlite3

import pytest

from stats import common, country_medals

INGRID_MAIOR, IANA_LEBEDEVA = 29820, 39939
AIN_RESULTS = "SELECT DISTINCT wg_ids FROM event_results WHERE country = 'AIN' AND wg_ids NOT LIKE '%|%'"


def represented(db, wg_id, family, year, category):
    return db.execute('''SELECT p.country FROM represented p JOIN competitions c USING(competition_id)
        WHERE wg_id = ? AND family = ? AND year = ? AND category = ?''', (wg_id, family, year, category)).fetchone()[0]


@pytest.fixture(scope='module')
def countries(db):
    db.row_factory = sqlite3.Row
    yield country_medals.collect(db, common.rule_json('country_medals.json'), common.european_federations())
    db.row_factory = None


def test_an_athlete_who_changed_country(db):
    """The case the owner saw: silver at the Pan American Championships of 2021 for Brazil, Portuguese today."""
    assert represented(db, INGRID_MAIOR, 'Continental Championships', 2021, 'Women Individual') == 'BRA'


def test_the_medal_leaves_the_country_of_today(countries):
    assert countries['POR']['total'] == {'gold': 19, 'silver': 36, 'bronze': 48}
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
