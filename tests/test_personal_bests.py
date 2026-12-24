"""Personal bests and national records, with cases confirmed in the result books."""
import sqlite3

import pytest

from stats import common, personal_bests

GABRIEL_ALBUQUERQUE = 68540
RYAN_MACCAGNAN = 68587
INGRID_MAIOR = 29820
GAO_LEI = 34094


@pytest.fixture(scope='module')
def database(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()


@pytest.fixture(scope='module')
def rows(database):
    return personal_bests.performances(database)


@pytest.fixture(scope='module')
def athletes(rows):
    return personal_bests.athletes(rows)


@pytest.fixture(scope='module')
def countries(rows, database):
    return personal_bests.countries(rows, database)


def only(entries, **wanted):
    found = [entry for entry in entries if all(entry[key] == value for key, value in wanted.items())]
    assert len(found) == 1
    return found[0]


def test_interrupted_routines_are_left_out(rows):
    """18.99 of Ricardo Santos in 2024 is a routine that stopped."""
    assert all(row['total'] != 18.99 for row in rows if row['discipline'] == 'TRA')


def test_world_cup_qualification_counts_for_the_best_score(athletes, countries):
    """65.90 in the qualification of Coimbra 2026 is above 64.69 of the World Championships 2025."""
    wanted = {'discipline': 'TRA', 'mark': 'total', 'period': '2025-'}
    assert only(athletes[GABRIEL_ALBUQUERQUE], **wanted)['value'] == 65.9
    record = only(countries['POR'], gender='Men', **wanted)
    assert (record['value'], record['wg_id']) == (65.9, GABRIEL_ALBUQUERQUE)


def test_a_competition_that_is_not_major_counts(athletes):
    """Final of the Loulé Cup 2023: difficulty 18.4, page 110 of the result book."""
    best = only(athletes[GABRIEL_ALBUQUERQUE], discipline='TRA', mark='difficulty', period='2013-2024', compulsory=None)
    assert (best['value'], best['year'], best['phase']) == (18.4, 2023, 'final')
    assert 'Loulé Cup' in best['event']


def test_a_team_final_counts_with_its_name(rows):
    """Team final of the World Championships 2025, page 85 of the result book; 60.60 was the best in an individual list."""
    best = personal_bests.best_marks(rows, 'wg_id')[RYAN_MACCAGNAN, 'TRA', 'Men', 'total', 0, '2025-']
    assert (best['total'], best['phase']) == (61.75, 'team final')


def test_each_version_of_the_compulsory_routine_has_its_own_bests(athletes):
    versions = {best['compulsory'] for bests in athletes.values() for best in bests}
    assert versions == {None, '2 difficulty elements', '4 difficulty elements'}


def test_a_record_counts_for_the_country_of_that_day(rows):
    """Ingrid Maior competed for Brazil until 2021."""
    own = [row for row in rows if row['wg_id'] == INGRID_MAIOR]
    assert {row['country'] for row in own if row['year'] <= 2021} == {'BRA'}
    assert {row['country'] for row in own if row['year'] > 2021} == {'POR'}


def test_the_same_periods_as_the_rules(athletes):
    """Execution of trampoline is out of 20 since 2017."""
    marks = [best for bests in athletes.values() for best in bests if best['discipline'] == 'TRA' and best['mark'] == 'execution']
    assert all(best['value'] <= 20 for best in marks if int(best['period'][:4]) >= 2017)


def test_the_bonus_printed_apart_is_part_of_the_difficulty(rows, countries):
    """Seljan Mahsudova, World Cup of Coimbra 2025, page 10: 16.0 + bonus 0.3, and 16.3 is what adds up to 55.92."""
    record = only(countries['AZE'], gender='Women', discipline='TRA', mark='difficulty', period='2025-')
    assert (record['value'], record['wg_id'], record['year']) == (16.3, 62718, 2025)
    routine = next(row for row in rows if row['wg_id'] == 62718 and row['total'] == 55.92)
    marks = ('difficulty', 'execution', 'time_of_flight', 'horizontal_displacement')
    assert sum(routine[mark] for mark in marks) == pytest.approx(routine['total'])


def test_a_much_easier_routine_is_a_personal_best_but_not_a_national_record(rows, database, athletes):
    """Artsiom Zhuk flew 18.785 seconds in a routine with a difficulty below 10 (owner, 22 December 2026)."""
    records = personal_bests.countries(rows, database)['BLR']
    record = next(one for one in records if one['mark'] == 'time_of_flight' and one['gender'] == 'Men' and not one['compulsory'])
    assert (record['name'], record['value']) == ('Stanislau Yaskevich', 18.64)
    assert any(best['value'] == 18.785 for bests in athletes.values() for best in bests if best['mark'] == 'time_of_flight')


def test_a_mark_of_a_small_competition_says_so(athletes, countries):
    everything = [best for lists in (athletes.values(), countries.values()) for bests in lists for best in bests]
    small = [best for best in everything if any(word in best['event'] for word in ('Cascais', 'Loulé', 'Scalabis'))]
    assert small and all(best['small'] for best in small)
    major = [best for best in everything if best['event'].startswith(('World Championships', 'World Cup', 'European Championships'))]
    assert major and not any('small' in best for best in major)


def test_the_longest_flight_of_all_is_not_taken_for_a_mistake(athletes):
    """19.685 on the official sheet of the World Cup of Valladolid in 2015. The limit of a possible flight used to be 19.5."""
    flights = [best for best in athletes[GAO_LEI] if best['mark'] == 'time_of_flight' and best['period'] == '2011-2016']
    assert [(best['value'], best['year'], best['event']) for best in flights if best['compulsory']] == [(19.685, 2015, 'World Cup Cat. A')]
