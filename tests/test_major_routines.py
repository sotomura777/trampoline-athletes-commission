"""Completed routines: both exercises of the qualification count, at every major competition."""

GABRIEL_ALBUQUERQUE = 68540


def value(db, sql, *parameters):
    return db.execute(sql, parameters).fetchone()[0]


def test_both_exercises_of_a_world_cup_qualification_count(db):
    """Asked for by the owner on 22 December 2026."""
    assert value(db, """SELECT COUNT(*) FROM major_routines WHERE event LIKE '%World Cup%' AND phase = 'qualification'""") > 8000
    assert value(db, """SELECT MAX(done) FROM (SELECT COUNT(*) AS done FROM major_routines WHERE event LIKE '%World Cup%'
        AND phase = 'qualification' GROUP BY wg_id, event_id)""") == 2


def test_no_semifinal_or_final_is_counted_twice(db):
    assert value(db, """SELECT COUNT(*) FROM (SELECT 1 FROM major_routines WHERE phase <> 'qualification'
        GROUP BY wg_id, event_id, phase HAVING COUNT(*) > 1)""") == 0


def test_an_interrupted_routine_counts_as_missed(db):
    """Spotted by the owner: Europeans of 2024, total 48.34 with about 8 elements."""
    assert value(db, """SELECT completed FROM major_routines WHERE wg_id = ? AND year = 2024 AND ROUND(total, 2) = 48.34
        AND event LIKE '%European%'""", GABRIEL_ALBUQUERQUE) == 0


def test_nine_elements_are_not_a_whole_routine(db):
    """The book of the Europeans of 2012 counts the elements of each exercise."""
    assert value(db, """SELECT COUNT(*) FROM major_routines m JOIN exercises e ON e.wg_id = CAST(m.wg_id AS TEXT) AND e.score = m.total
        AND e.event_id = m.event_id WHERE m.completed = 1 AND e.elements = '9 elements'""") == 0


def test_small_competitions_and_tests_stay_out(db):
    assert value(db, """SELECT COUNT(*) FROM major_routines WHERE event LIKE '%Loul_ Cup%' OR event LIKE '%Scalabis%'
        OR event LIKE '%Test Event%' OR event LIKE '%South American%'""") == 0
