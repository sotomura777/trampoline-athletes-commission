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
    assert value(db, repeated.format('event_results', 'event_id, category, wg_ids, gymnasts, result_id')) == 0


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


def test_juniors_never_win_senior_medals(db):
    """Europeans 2018 and 2021 and the African Championships 2018 had juniors and seniors in one event (found on 21/12)."""
    events = db.execute("""SELECT c.year, c.name, r.category, COUNT(*) FROM results r JOIN competitions c USING(competition_id)
        WHERE c.level = 'senior' AND c.family = 'Continental Championships' AND r.is_team = 0 AND r.discipline <> 'SYN'
          AND r.rank_final = 1 GROUP BY 1, 2, 3 HAVING COUNT(*) > 1""").fetchall()
    ties = [(2012, 'European Championships 2012 ST PETERSBURG', 'Women Tumbling', 2),   # Letsche and Korobeynikova, 65.2 each
            (2016, 'Pan American Championships 2016 BOGOTA (COL)', 'Women Double-Mini', 2)]   # Oh and Colombo, and no second place
    assert events == ties
    level = """SELECT level FROM v_medals WHERE year = 2018 AND family LIKE '%Continental%' AND category = 'Men Individual'
        AND rank_final = 1 AND lastname = ?"""
    assert value(db, level, 'LITVINOVICH') == 'junior'
    assert value(db, level, 'GANCHINHO') == 'senior'


def test_separating_juniors_loses_no_result(db):
    counted_once_in_two_profiles = value(db, """SELECT 22817 + 12287 - COUNT(*) FROM results WHERE status IS NULL""")
    assert 0 <= counted_once_in_two_profiles <= 15


def test_the_world_champions_of_the_team_all_around_are_nine(db):
    """Nanjing 2026: the result book names the nine who competed in the final, the official list only six."""
    names, ids = db.execute("SELECT gymnasts, wg_ids FROM event_results WHERE result_id = 440842").fetchone()
    assert len(names.split(' / ')) == len(ids.split('|')) == 9
    assert 'NARTOV Dmitrii' in names
