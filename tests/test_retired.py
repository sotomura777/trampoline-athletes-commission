"""Retired after 8 years without a senior competition, decided by the owner on 22 December 2026 with these athletes as examples."""


def status(db, last_name, first_name):
    rows = db.execute('SELECT status, retired_by_rule FROM athletes WHERE lastname = ? AND firstname = ?', (last_name, first_name))
    return rows.fetchall()


def test_karavaeva_and_nikitin_are_retired(db):
    assert status(db, 'KARAVAEVA', 'Irina') == [('retired', 1)]
    assert status(db, 'NIKITIN', 'Yuriy') == [('retired', 1)]


def test_who_stopped_in_2021_is_still_active(db):
    assert status(db, 'USHAKOV', 'Dmitrii') == [('active', 0)]


def test_the_official_register_still_counts(db):
    assert status(db, 'MOSKALENKO', 'Alexander') == [('retired', 0)]
