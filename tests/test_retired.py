"""Retired after 4 years without a senior competition, decided by the owner on 22 December 2026 with these athletes as examples."""
import pytest


def status(db, last_name, first_name):
    rows = db.execute('SELECT status, retired_by_rule FROM athletes WHERE lastname = ? AND firstname = ?', (last_name, first_name))
    return rows.fetchall()


def test_karavaeva_and_nikitin_are_retired(db):
    assert status(db, 'KARAVAEVA', 'Irina') == [('retired', 1)]
    assert status(db, 'NIKITIN', 'Yuriy') == [('retired', 1)]


@pytest.mark.parametrize('last_name, first_name', [('MACLENNAN', 'Rosannagh'), ('DONG', 'Dong'), ('GAO', 'Lei'), ('USHAKOV', 'Dmitrii')])
def test_who_stopped_in_2021_is_retired(db, last_name, first_name):
    assert status(db, last_name, first_name) == [('retired', 1)]


def test_who_still_competes_is_active(db):
    assert status(db, 'LITVINOVICH', 'Ivan') == [('active', 0)]


def test_a_small_competition_counts_as_competing(db):
    """Nobody marked by the rule has a senior routine in the last years, in any competition we hold."""
    routines = db.execute("""SELECT COUNT(*) FROM exercises JOIN athletes ON CAST(athletes.wg_id AS TEXT) = exercises.wg_id
        WHERE exercises.level = 'senior' AND exercises.year > 2022 AND retired_by_rule = 1""").fetchone()[0]
    assert routines == 0


def test_the_official_register_still_counts(db):
    assert status(db, 'MOSKALENKO', 'Alexander') == [('retired', 0)]
