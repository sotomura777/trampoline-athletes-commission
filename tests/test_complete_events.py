"""The competitions that the official results service does not have: they come from the result books and the lists of places."""
import sqlite3

import pytest

from stats import athlete_extras, power_ranking

DE_WOLFF = 'DE WOLFF Guitho'


def test_the_europeans_of_2022_count_for_the_ranking(db):
    winners = db.execute("""SELECT category, gymnasts FROM event_results WHERE event_id = 'eu2022' AND rank_final = 1
        AND category IN ('Men Individual', 'Women Individual', 'Men Double-Mini')""").fetchall()
    assert dict(map(tuple, winners)) == {
        'Men Individual': 'MORANTE Allan', 'Women Individual': 'PAGE Bryony', 'Men Double-Mini': 'FRANCO David'}


@pytest.fixture(scope='module')
def database(db):
    db.row_factory = sqlite3.Row
    yield db
    db.row_factory = None


@pytest.mark.parametrize('category, first', [('Men Double-Mini', 'FRANCO David'), ('Men Synchro', 'ABREU Diogo / FERREIRA Pedro')])
def test_the_best_of_2022_with_the_europeans_in(database, category, first):
    europe = power_ranking.season(database, 2022, power_ranking.common.european_federations())
    assert europe[category][0][1] == first


def test_fifth_in_the_first_final_is_a_finalist(db):
    places = db.execute("""SELECT rank_semifinal, rank_final FROM event_results WHERE gymnasts = ? AND year = 2026 AND city = 'ALKMAAR'
        AND category = 'Men Double-Mini' AND level = 'senior'""", (DE_WOLFF,)).fetchall()
    assert [tuple(row) for row in places] == [(None, 5)]


def test_worlds_of_2023_have_the_places_of_the_semifinal(db):
    """The service gives Final 1 as the semifinal. In the book there were 24 semifinalists in tumbling, and eight finalists."""
    counted = db.execute("""SELECT COUNT(rank_semifinal), COUNT(rank_final) FROM event_results WHERE year = 2023 AND city = 'BIRMINGHAM'
        AND category = 'Men Tumbling' AND level = 'senior'""").fetchone()
    assert tuple(counted) == (24, 8)


def test_nobody_is_twice_in_the_same_final(db):
    twice = db.execute("""SELECT start, city, category, wg_ids FROM event_results WHERE level = 'senior' AND rank_final IS NOT NULL
        AND wg_ids IS NOT NULL AND year >= 2009 GROUP BY start, city, category, wg_ids HAVING COUNT(*) > 1""").fetchall()
    assert twice == []


def test_places_of_the_service_stay_when_someone_was_annulled(db):
    """Tokyo 2019: the book has Camilla Gomes, the service does not and the others moved up."""
    assert db.execute("""SELECT COUNT(*) FROM event_results WHERE year = 2019 AND city = 'TOKYO' AND category = 'Women Individual'
        AND level = 'senior' AND gymnasts = 'GOMES Camilla' AND source <> 'official results'""").fetchone()[0] == 0


def test_recent_form_says_final(database):
    form = athlete_extras.recent_form(database)
    wg_id = database.execute("SELECT wg_id FROM athletes WHERE lastname = 'DE WOLFF' AND firstname = 'Guitho'").fetchone()[0]
    assert [row[4] for row in form[wg_id] if row[2] == 'Alkmaar'] == ['final']


def test_left_out_by_the_country_limit_straight_from_the_qualification():
    """Without a semifinal the phase earned is the final: the points of its last place."""
    row = {'rank_final': None, 'rank_semifinal': None, 'rank_qualif': 3}
    assert power_ranking.place_of(row, finalists=8, semifinalists=0) == 8
    assert power_ranking.place_of(row | {'rank_qualif': 9}, finalists=8, semifinalists=0) == 9


def test_number_of_an_athlete_who_changed_country(db):
    """Kateryna Kuleshova jumped for Ukraine in 2022 and has the profile in Bulgaria: the number is in the pair of the same competition."""
    numbers = db.execute("""SELECT DISTINCT wg_id FROM exercises WHERE event_id = 'eu2022' AND athlete = 'KULESHOVA Kateryna'""").fetchall()
    assert [row[0] for row in numbers] == ['58977']


def test_best_marks_of_the_europeans_come_from_the_books(db):
    """The older extraction missed the second routine of Florestan Riou in 2026 and had nothing of 2012, 2014 and 2021."""
    best = db.execute("""SELECT best_total, best_difficulty FROM v_europeans_best
        WHERE year = 2026 AND athlete_name = 'RIOU Florestan'""").fetchone()
    assert tuple(best) == (60.12, 18.7)
    years = {row[0] for row in db.execute('SELECT DISTINCT year FROM v_europeans_best')}
    assert years == {2012, 2014, 2016, 2018, 2021, 2022, 2024, 2026}
