"""The legends and the record book of the whole world."""
import sqlite3

import pytest

from stats import common, legends, record_book


@pytest.fixture(scope='module')
def database(db):
    connection = sqlite3.connect(db.execute('PRAGMA database_list').fetchone()[2])
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()


@pytest.fixture(scope='module')
def cards(database):
    return legends.collect(database)


@pytest.fixture(scope='module')
def book(database):
    return record_book.collect(database)


def names(cards):
    return [' & '.join(athlete['last'] for athlete in card['athletes']) for card in cards]


def line(championships, **wanted):
    found = [one for one in championships if all(one.get(key) == value for key, value in wanted.items())]
    assert len(found) == 1
    return found[0]['marks']


def test_olympic_champions_are_the_first_legends(cards):
    """Dong Dong and Rosie MacLennan stopped in 2021, asked for by the owner."""
    assert names(cards['TRA']['Men'])[:2] == ['Dong', 'Moskalenko']
    assert names(cards['TRA']['Women'])[:3] == ['Maclennan', 'He', 'Karavaeva']
    assert names(cards['SYN']['Women'])[0] == 'Movchan & Tsyhuleva'


@pytest.mark.parametrize('discipline, gender, champion, medals', [
    ('TRA', 'Women', 'Wills', (5, 0, 0)),
    ('TRA', 'Men', 'Krasnochapka', (3, 1, 1)),
    ('DMT', 'Men', 'Austine', (3, 1, 2)),
    ('TUM', 'Women', 'Hollembeak', (3, 0, 0)),
])
def test_champions_without_an_official_profile_have_a_card(cards, discipline, gender, champion, medals):
    card = next(card for card in cards[discipline][gender] if card['athletes'][0]['last'] == champion)
    assert (card['gold'], card['silver'], card['bronze']) == medals
    assert card['athletes'][0]['wg_id'] is None


def test_the_medals_of_the_teams_are_apart(cards):
    """Levon Petrosian: nine titles with the teams, five in the individual event. Trampoline already showed them apart."""
    card = next(card for card in cards['TUM']['Men'] if card['athletes'][0]['last'] == 'Petrosian')
    assert (card['gold'], card['silver'], card['bronze']) == (5, 1, 1)
    assert card['teams'] == {'gold': 4, 'silver': 0, 'bronze': 0}


def test_nobody_has_two_cards(cards):
    for genders in cards.values():
        for group in genders.values():
            assert len(names(group)) == len({str(card['athletes']) for card in group})


def test_rayshine_harris_is_a_man(cards):
    """The official profile says female. World champion of men's tumbling in 1996."""
    assert 'Harris' in names(cards['TUM']['Men']) and 'Harris' not in names(cards['TUM']['Women'])


def test_highest_difficulty_ever(book):
    """24.3 of Gabriel Albuquerque in the qualification of the World Championships 2026, page 30 of the result book."""
    best = line(book['worlds'], discipline='TRA', gender='Men', year=2026)['difficulty']
    assert (best['value'], [holder['name'] for holder in best['holders']]) == (24.3, ['Gabriel Albuquerque'])


def test_the_compulsory_routine_is_apart(book):
    voluntary = line(book['worlds'], discipline='TRA', gender='Men', year=2019, compulsory=None)
    compulsory = line(book['worlds'], discipline='TRA', gender='Men', year=2019, compulsory='4 difficulty elements')
    assert voluntary['difficulty']['value'] > 15 > compulsory['difficulty']['value']


def test_every_holder_of_the_world_has_a_page(book, database):
    pages = {row[0] for row in database.execute('SELECT DISTINCT wg_id FROM results')}
    holders = {holder['wg_id'] for one in book['worlds'] for best in one['marks'].values() for holder in best['holders']}
    assert holders - {None} <= pages


def test_the_europeans_count_every_phase(book):
    """Vasco Peso, champion in Portimão, did his 13.1 in the final.
    The 17.9 of Luba Golovina in 2022 came from a much easier routine."""
    best = line(book['europeans'], discipline='TUM', gender='Men', year=2026)['difficulty']
    assert (best['value'], best['holders'][0]['name']) == (13.1, 'Vasco Peso')
    assert line(book['europeans'], discipline='TRA', gender='Women', year=2022, compulsory=None)['execution']['value'] == 16.6
    assert {one['year'] for one in book['europeans'] if one['discipline'] == 'TRA'} == {2012, 2014, 2016, 2018, 2021, 2022, 2024, 2026}


def test_the_list_of_every_competition_says_where(book):
    """The best score of 2026 was in a World Cup, higher than at the Worlds."""
    best = line(book['all'], discipline='TRA', gender='Men', year=2026)['total']
    assert (best['value'], best['holders'][0]['name'], best['holders'][0]['place']) == (67.17, 'Zisai Wang', 'World Cup, Arosa')
    assert 'place' not in line(book['worlds'], discipline='TRA', gender='Men', year=2026)['total']['holders'][0]


def test_the_best_of_all_is_the_best_of_the_kinds(book):
    for one in book['all']:
        for kind in ('olympics', 'worlds', 'europeans', 'world_cups'):
            for own in book[kind]:
                if all(own.get(key) == one.get(key) for key in ('discipline', 'gender', 'year', 'compulsory')):
                    assert all(one['marks'][mark]['value'] >= best['value'] for mark, best in own['marks'].items())


def test_an_easy_pass_is_not_a_record_of_execution(book):
    """Worlds 2023: 19.1 of Matilde Santos with a difficulty of 3.6. Women need 4 and men 6 (owner, 22 December 2026)."""
    easy = {'discipline': 'TUM', 'gender': 'Women', 'compulsory': 0, 'execution': 19.1, 'difficulty': 3.6}
    assert not common.can_be_a_record(easy, 'execution')
    assert common.can_be_a_record(easy, 'difficulty')
    assert common.can_be_a_record(easy | {'difficulty': 4}, 'execution')
    assert not common.can_be_a_record(easy | {'gender': 'Men', 'difficulty': 5.9}, 'execution')
    best = line(book['worlds'], discipline='TUM', gender='Women', year=2023)['execution']
    assert best['value'] == 19.2
