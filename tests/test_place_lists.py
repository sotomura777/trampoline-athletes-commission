"""World Cup stages of 1993-2013 and games and continental championships outside Europe (database/build/place_lists.py)."""
import sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'database'))
from build import exercises, place_lists  # noqa: E402

Row = namedtuple('Row', 'discipline gender kind phase rank score country wg_ids status')


def result(db, lastname, competition, category):
    return db.execute('''SELECT CAST(rank_final AS INTEGER), results.status FROM results JOIN competitions USING(competition_id)
        JOIN athletes USING(wg_id) WHERE lastname = ? AND name LIKE ? || '%' AND category = ?''',
                      (lastname, competition, category)).fetchall()


def test_medals_of_the_world_cup_stages(db):
    """Salzgitter 2011: official result sheets. Ghent, Kawasaki and others have only one source and say so."""
    assert result(db, 'RENTE', 'World Cup 2011 SALZGITTER', 'Women Individual') == [(3, 'official')]
    assert result(db, 'GANCHINHO', 'World Cup 2008 WROCLAW', 'Men Synchro') == [(1, 'official')]
    assert result(db, 'GANCHINHO', 'World Cup 2011 KAWASAKI', 'Men Individual') == [(3, 'one_source')]


def test_no_medal_where_only_the_sum_of_two_phases_is_known(db):
    individual = """SELECT COUNT(*) FROM results JOIN competitions USING(competition_id)
        WHERE name LIKE 'World Cup 2011 ODENSE%' AND discipline = 'TRA' AND rank_final IS NOT NULL"""
    assert db.execute(individual).fetchone()[0] == 0
    assert result(db, 'GANCHINHO', 'World Cup 2011 ODENSE', 'Men Synchro') == [(2, 'official')]


def test_double_mini_beside_a_world_cup_is_not_in_the_series(db):
    beside = """SELECT COUNT(*) FROM results JOIN competitions USING(competition_id)
        WHERE discipline = 'DMT' AND (name LIKE 'World Cup 2007 QUEBEC%' OR name LIKE 'World Cup 2007 ST. PETERSBURG%')"""
    assert db.execute(beside).fetchone()[0] == 0


def test_the_two_halves_of_a_world_cup_of_2019_are_not_doubled(db):
    twice = """SELECT COUNT(*) FROM (SELECT 1 FROM results JOIN competitions USING(competition_id)
        WHERE name = 'FIG World Cup 2019 BAKU (AZE)' GROUP BY wg_id, category HAVING COUNT(*) > 1)"""
    assert db.execute(twice).fetchone()[0] == 0


def test_the_second_final_decides_the_first_places():
    rows = [Row('DMT', 'Men', 'individual', 'final 1', 1, 28.0, 'POR', '1', 'official'),
            Row('DMT', 'Men', 'individual', 'final 1', 2, 27.0, 'ESP', '2', 'official'),
            Row('DMT', 'Men', 'individual', 'final 2', 1, 29.0, 'ESP', '2', 'official')]
    places = {place[2]: place[4] for place, _ in place_lists.places_in_list(rows)}
    assert places == {2: 1}   # the other finalist has no place that Final 2 gives


def test_the_first_routine_of_seniors_until_2021_is_the_compulsory_one(db):
    """Some sheets do not name it. Pedro Ferreira, Loulé 2018: 18.93 s in the compulsory routine is not a voluntary best."""
    kinds = """SELECT exercise_type FROM exercises WHERE year = 2018 AND city = 'Loule' AND athlete = 'FERREIRA Pedro'
        AND time_of_flight = 18.93"""
    assert db.execute(kinds).fetchall() == [(exercises.COMPULSORY,)]
    assert exercises.COMPULSORY_UNTIL == 2021
