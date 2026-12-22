"""One average score for each period with the same rules. The owner chose it with his own profile as the example."""

PEDRO_FERREIRA = 30376


def test_no_average_for_a_career_or_a_cycle(db):
    mixed = db.execute("SELECT COUNT(*) FROM v_efficiency_major WHERE period_type != 'year' AND avg_total_completed IS NOT NULL")
    assert mixed.fetchone()[0] == 0


def test_the_owner_has_one_average_for_each_period(db):
    rows = db.execute('SELECT period, completed_routines, average FROM average_by_period WHERE wg_id = ? ORDER BY period',
                      (PEDRO_FERREIRA,)).fetchall()
    assert [period for period, _, _ in rows] == ['2011-2016', '2017-2024', '2025-']
    career, = db.execute('SELECT AVG(total) FROM major_routines WHERE wg_id = ? AND completed = 1 AND compulsory = 0',
                         (PEDRO_FERREIRA,)).fetchone()
    assert round(career, 2) == 58.88
    assert round(sum(count * average for _, count, average in rows) / sum(count for _, count, _ in rows), 2) == 58.88
