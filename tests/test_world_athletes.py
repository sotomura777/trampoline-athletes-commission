"""Athletes from outside Europe: their own files, and nothing changed for the European ones."""
import sqlite3

import pytest

from stats import athlete_extras, common, power_ranking, world_athletes

GABRIEL_ALBUQUERQUE = 68540


@pytest.fixture(scope='module')
def database(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()


@pytest.fixture(scope='module')
def world(database):
    return world_athletes.collect(database)


def named(index, name):
    return next(athlete for athlete in index['athletes'] if athlete['name'] == name)


def olympic_places(files, wg_id, database):
    years = {row['competition_id']: row['year'] for row in database.execute(
        "SELECT competition_id, year FROM competitions WHERE family = 'Olympic Games'")}
    return {years[result['competition_id']]: result['final'] for result in files[wg_id]['results'] if result['competition_id'] in years}


def test_olympic_medals_of_two_champions(world, database):
    """Rosannagh MacLennan won in 2012 and 2016; Dong Dong won in 2012 and has a medal of each colour."""
    index, files = world
    assert {2012: 1, 2016: 1}.items() <= olympic_places(files, named(index, 'Rosannagh Maclennan')['id'], database).items()
    assert {2008: 3, 2012: 1, 2016: 2, 2020: 2}.items() <= {
        2020 if year == 2021 else year: place
        for year, place in olympic_places(files, named(index, 'Dong Dong')['id'], database).items()}.items()


def test_best_result_is_the_most_important_one(world):
    index, files = world
    best = files[named(index, 'Rosannagh Maclennan')['id']]['best_results'][0]
    assert (best['place'], best['year'], best['event']) == (1, 2016, 'Women Individual')
    olympic_champion = files[named(index, 'Dong Dong')['id']]['best_results'][0]
    assert (olympic_champion['place'], olympic_champion['year'], olympic_champion['event']) == (1, 2012, 'Men Individual')


def test_europeans_are_not_in_the_list(world):
    index, files = world
    europe = common.european_federations()
    assert not [athlete for athlete in index['athletes'] if athlete['country'] in europe]
    assert {athlete['id'] for athlete in index['athletes']} == set(files)
    assert GABRIEL_ALBUQUERQUE not in files


def test_regional_competitions_do_not_count_for_medals(database):
    levels = {row['level'] for row in database.execute("SELECT level FROM competitions WHERE name LIKE '%Suramericanos%'")}
    assert levels == {'regional'}


def test_every_official_medal_outside_europe_is_in_the_results(database):
    """The place in the results of the event and in the profile of the athlete are the same."""
    europe = common.european_federations()
    country = dict(tuple(row) for row in database.execute('SELECT wg_id, country_code FROM athletes'))
    own = {tuple(row) for row in database.execute(
        'SELECT wg_id, year, category, rank_final FROM results JOIN competitions USING (competition_id)')}
    checked = 0
    events = ",".join("?" * len(power_ranking.EVENTS))
    for members, *medal in database.execute(f"""SELECT wg_ids, year, category, rank_final FROM event_results WHERE level = 'senior'
            AND rank_final <= 3 AND wg_ids IS NOT NULL AND category IN ({events})""", power_ranking.EVENTS):
        for member in map(int, members.split('|')):
            if country.get(member, 'POR') not in europe:
                checked += 1
                assert (member, *medal) in own
    assert checked > 700


def test_ranking_of_the_world_has_the_points_of_the_ranking_of_europe(database):
    world_points = {row[0]: row[3] for row in power_ranking.season(database, 2026)['Men Individual']}
    europe = power_ranking.season(database, 2026, common.european_federations())['Men Individual']
    assert europe and all(world_points[row[0]] == row[3] for row in europe)
    assert len(world_points) > len(europe)


def test_form_has_the_newest_competition_first(database):
    form = athlete_extras.recent_form(database)[GABRIEL_ALBUQUERQUE]
    assert len(form) == athlete_extras.FORM_LENGTH
    assert [row[0] for row in form] == sorted((row[0] for row in form), reverse=True)
