"""The preview of a competition, against what really happened at Cottbus 2026."""
import pytest

from stats import competition_preview, history

COTTBUS = 18306
PEDRO_FERREIRA, DIOGO_ABREU, YUSEI_MATSUMOTO = 30376, 23725, 74182


@pytest.fixture(scope='module')
def cottbus(db):
    found = competition_preview.preview(db, COTTBUS)
    return {(block['discipline'], block['gender']): block for block in found['events']}


def test_disciplines_and_genders_are_never_mixed(cottbus):
    assert set(cottbus) == {('TRA', 'Women'), ('TRA', 'Men'), ('SYN', 'Women'), ('SYN', 'Men'), ('SYN', 'Mixed')}


def test_the_form_uses_nothing_from_the_competition_itself(cottbus):
    for block in cottbus.values():
        assert all(place['start'] < '2026-10-17' for rival in block['entries'] for place in rival['last_places'])


def test_a_pair_is_one_entry(cottbus):
    pair = next(rival for rival in cottbus['SYN', 'Men']['entries'] if PEDRO_FERREIRA in rival['wg_ids'])
    assert sorted(pair['wg_ids']) == sorted([PEDRO_FERREIRA, DIOGO_ABREU])
    assert (pair['group'], pair['start']) == (2, 7)


def test_the_real_podium(cottbus):
    winner = cottbus['TRA', 'Men']['result']['finalists'][0]
    assert winner['wg_ids'] == [YUSEI_MATSUMOTO] and winner['score'] == 63.32


def test_who_is_entered_and_when(db):
    found = competition_preview.preview(db, COTTBUS)
    assert found['entered'] == {'athletes': 75, 'countries': 19}
    assert (found['event']['start'], found['event']['end']) == ('2026-10-17', '2026-10-18')


def test_who_did_not_jump_has_no_place(db):
    """Entered athletes without a rank used to get a place at the bottom of the list."""
    jumped = history.results_of(db, 'TRA', 'Men', event_id=COTTBUS)
    assert len(jumped) == 44


def test_form_index():
    place = history.Place(1, '2026-01-01', 'World Cup', 'BAKU', 1, None, True)
    assert history.form_of([place] * 5) == 60
    assert history.form_of([place]) == 12


def test_names_are_written_as_people_write_them():
    assert history.display_name('PATISSO COLONNA Samuele') == 'Samuele Patisso Colonna'
    assert history.display_name('MCKENNA Molly') == 'Molly McKenna'


def test_the_list_of_competitions_starts_with_the_latest(db):
    events = [competition_preview.competition(db, event_id) for event_id in (COTTBUS, 18189)]
    assert [(row['name'], row['city']) for row in competition_preview.index_of(events)] == [
        ('World Championships', 'Nanjing'), ('World Cup', 'Cottbus')]
