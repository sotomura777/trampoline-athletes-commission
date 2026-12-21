"""The database against facts the owner confirmed and against mistakes that already happened once."""

PEDRO_FERREIRA_1997 = 30376   # the owner; another Pedro Ferreira was born in 2004 (82953)


def value(db, sql, *parameters):
    return db.execute(sql, parameters).fetchone()[0]


def test_every_result_belongs_to_a_known_athlete_and_competition(db):
    assert value(db, 'SELECT COUNT(*) FROM results WHERE wg_id NOT IN (SELECT wg_id FROM athletes)') == 0
    assert value(db, 'SELECT COUNT(*) FROM results WHERE competition_id NOT IN (SELECT competition_id FROM competitions)') == 0


def test_no_result_is_counted_twice(db):
    repeated = 'SELECT COUNT(*) FROM (SELECT 1 FROM {} GROUP BY {} HAVING COUNT(*) > 1)'
    assert value(db, repeated.format('results', 'wg_id, competition_id, category')) == 0
    assert value(db, repeated.format('event_results', 'event_id, category, wg_ids, result_id')) == 0


def test_a_final_also_counts_as_a_semifinal(db):
    """Confirmed by the owner: 7 semifinals at World Championships, 2023 included (final, no semifinal in the source)."""
    semifinals = value(db, """SELECT COUNT(*) FROM event_results
        WHERE wg_ids = ? AND category = 'Men Individual' AND level = 'senior' AND event LIKE '%World Championships%'
          AND (rank_semifinal IS NOT NULL OR rank_final IS NOT NULL)""", str(PEDRO_FERREIRA_1997))
    assert semifinals == 7


def test_an_interrupted_routine_is_not_complete(db):
    """Spotted by the owner: Gabriel Albuquerque, Europeans 2024, total 48.34 with about 8 elements."""
    completed = value(db, """SELECT completed FROM europeans_qualification_routines
        WHERE year = 2024 AND athlete_name = 'ALBUQUERQUE Gabriel' AND total = 48.34""")
    assert completed == 0


def test_world_cup_events_are_told_apart_by_id(db):
    """Several World Cups share one title in the same year, so the name never identifies a competition."""
    same_title = "SELECT COUNT(DISTINCT event_id) FROM event_results WHERE event = 'FIG World Cup 2026'"
    assert value(db, same_title) > 1


def test_corrections_are_applied(db):
    assert value(db, 'SELECT COUNT(*) FROM corrections') > 0
    assert value(db, 'SELECT COUNT(*) FROM corrections WHERE rows_changed < 1') == 0
    assert value(db, "SELECT level FROM competitions WHERE name LIKE '53rd Nissen Cup 2026 Junior%'") == 'junior'
