"""The legends and the record book, of Europe and of the whole world."""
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


def test_only_europeans_in_the_list_of_europe(cards):
    europe = common.european_federations()
    assert all(card['country'] in europe for genders in cards['europe'].values() for group in genders.values() for card in group)


def test_the_order_of_europe_is_the_one_the_page_had(cards):
    assert names(cards['europe']['TRA']['Women'])[:3] == ['Karavaeva', 'Dogonadze', 'Tsyhuleva']
    assert names(cards['europe']['SYN']['Women'])[0] == 'Movchan & Tsyhuleva'


def test_olympic_champions_are_legends_of_the_world(cards):
    """Dong Dong and Rosie MacLennan stopped in 2021, asked for by the owner. Lu Chunlong and He Wenna won in 2008."""
    assert names(cards['world']['TRA']['Men'])[:3] == ['Dong', 'Moskalenko', 'Lu']
    assert names(cards['world']['TRA']['Women'])[:2] == ['Maclennan', 'He']


def test_highest_difficulty_ever(book):
    """24.3 of Gabriel Albuquerque in the qualification of the World Championships 2026, page 30 of the result book."""
    best = line(book['world'], discipline='TRA', gender='Men', year=2026)['difficulty']
    assert (best['value'], [holder['name'] for holder in best['holders']]) == (24.3, ['Gabriel Albuquerque'])


def test_the_compulsory_routine_is_apart(book):
    voluntary = line(book['world'], discipline='TRA', gender='Men', year=2019, compulsory=None)
    compulsory = line(book['world'], discipline='TRA', gender='Men', year=2019, compulsory='4 difficulty elements')
    assert voluntary['difficulty']['value'] > 15 > compulsory['difficulty']['value']


def test_every_holder_of_the_world_has_a_page(book, database):
    pages = {row[0] for row in database.execute('SELECT DISTINCT wg_id FROM results')}
    holders = {holder['wg_id'] for one in book['world'] for best in one['marks'].values() for holder in best['holders']}
    assert holders - {None} <= pages


def test_the_europeans_count_every_phase(book):
    """Vasco Peso, champion in Portimão, did his 13.1 in the final.
    The 17.9 of Luba Golovina in 2022 came from a much easier routine."""
    best = line(book['europe'], discipline='TUM', gender='Men', year=2026)['difficulty']
    assert (best['value'], best['holders'][0]['name']) == (13.1, 'Vasco Peso')
    assert line(book['europe'], discipline='TRA', gender='Women', year=2022, compulsory=None)['execution']['value'] == 16.6
    assert {one['year'] for one in book['europe'] if one['discipline'] == 'TRA'} == {2012, 2014, 2016, 2018, 2021, 2022, 2024, 2026}
