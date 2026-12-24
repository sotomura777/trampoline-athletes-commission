"""The body in the air (/feats): the numbers against the database, and the choices of the owner."""
import pytest

from stats import body_facts, common

RULES = common.rule_json('body_facts.json')


@pytest.fixture(scope='module')
def site(db):
    return body_facts.collect(db, RULES)


def panel(site, name):
    return next(panel for panel in site['panels'] if panel['id'] == name)


def test_the_seven_chosen_by_the_owner_in_his_order(site):
    assert [panel['id'] for panel in site['panels']] == ['height', 'load', 'push', 'race', 'speed', 'spin', 'ages']


def test_the_longest_flights_are_still_the_longest(db):
    longest = """SELECT max(time_of_flight) FROM exercises WHERE discipline = 'TRA' AND gender = ?"""
    for who, gender, seconds in (('man', 'Men', 19.685), ('woman', 'Women', 17.765)):
        assert body_facts.flight(db, RULES['routines'][who]) == seconds == db.execute(longest, (gender,)).fetchone()[0]


def test_height_and_speed_of_gao_lei(site):
    gao_lei = site['heights'][0]
    assert (gao_lei['rise'], gao_lei['feet'], gao_lei['speed']) == (4.752, 5.9, 34.8)
    assert '4.75 metres' in gao_lei['text'] and '35 km/h' in panel(site, 'speed')['text']
    assert '19.69 seconds' in panel(site, 'race')['text']


def test_each_height_passes_what_its_title_says(site):
    outside = {'giraffe': 5.7, 'double-decker': 4.4, 'hoop': 3.05}
    for jump in site['heights']:
        assert jump['feet'] > next(height for name, height in outside.items() if name in jump['title'])


def test_thirteen_people_and_three_times_a_record(site):
    push = body_facts.comparisons()['push']['value'] / RULES['gravity']
    assert round(push / RULES['person_kg']) == 13
    assert site['spin'] == {'gymnast': 107.1, 'vinyl': 33.33}


def test_the_ages(site, db):
    assert [one['age'] for one in site['ages']] == [17, 25, 39, 44, 83]
    oldest = """SELECT max(e.year - a.year_of_birth) FROM exercises e JOIN athletes a ON a.wg_id = e.wg_id
        WHERE e.event_type = ? AND e.level = 'senior'"""
    assert db.execute(oldest, ('World Championships',)).fetchone()[0] == 44
    assert db.execute(oldest, ('Olympic Games',)).fetchone()[0] == 39


def test_every_comparison_has_a_source(site):
    assert all(row['url'].startswith('https://') for row in body_facts.comparisons().values())
    assert all(panel['sources'] and panel['detail'] for panel in site['panels'])
