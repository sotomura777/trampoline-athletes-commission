"""Share cards against cases checked in the results books."""
import sqlite3

import pytest

from stats import common, share_cards
from stats.common import rule_json
from stats.share_card_results import importance, ordinal, person

GABRIEL_ALBUQUERQUE = 68540
PEDRO_FERREIRA = 30376
ZENKIN = 30235


@pytest.fixture(scope='module')
def athletes(db):
    file = db.execute('PRAGMA database_list').fetchone()[2]
    connection = sqlite3.connect(file)
    connection.row_factory = sqlite3.Row
    yield share_cards.collect(connection)['athletes']
    connection.close()


def moment(athletes, wg_id, moment_id):
    return next(item for item in athletes[wg_id]['moments'] if item['id'] == moment_id)


def test_confirmed_world_record_comes_first(athletes):
    first = athletes[GABRIEL_ALBUQUERQUE]['moments'][0]
    assert (first['label'], first['value']) == ('World record', '24.3')
    assert first['event'] == 'World Championships 2026, Nanjing'


def test_world_record_only_when_confirmed(athletes):
    holders = {wg_id for wg_id, card in athletes.items() if any(item['kind'] == 'world_record' for item in card['moments'])}
    assert holders == {int(row['wg_id']) for row in common.rule_rows('world_records.csv')}


def test_world_cup_qualification_counts_for_the_best_score(athletes):
    assert moment(athletes, GABRIEL_ALBUQUERQUE, 'tra-score')['value'] == '65.90'
    assert moment(athletes, PEDRO_FERREIRA, 'tra-score')['value'] == '61.67'


def test_time_of_flight(athletes):
    assert moment(athletes, PEDRO_FERREIRA, 'tra-time_of_flight')['value'] == '18.01'


def test_european_title(athletes):
    title = moment(athletes, PEDRO_FERREIRA, '17273-men-individual')
    assert (title['label'], title['event']) == ('European champion', 'European Championships 2024, Guimaraes')


def test_suspicious_value_is_left_out(athletes):
    assert '18.11' not in {item['value'] for item in athletes.get(ZENKIN, {'moments': []})['moments']}


def test_only_european_federations(athletes):
    assert {card['country'] for card in athletes.values()} <= common.european_federations()


def test_every_moment_can_be_drawn(athletes):
    for card in athletes.values():
        ids = [item['id'] for item in card['moments']]
        assert len(ids) == len(set(ids))
        assert all(item[key] for item in card['moments'] for key in ('label', 'value', 'caption', 'event'))


def test_words():
    assert [ordinal(place) for place in (1, 2, 3, 11, 22)] == ['1st', '2nd', '3rd', '11th', '22nd']
    assert person('ALBUQUERQUE Gabriel') == 'Gabriel Albuquerque'


def test_first_medal_is_the_individual_one(athletes):
    """Silver in Coimbra 2022: only the result book has it, the official service has no places."""
    first = moment(athletes, PEDRO_FERREIRA, 'first-medal-tra')
    assert (first['label'], first['event']) == ('First individual medal', 'World Cup 2022, Coimbra')


def test_season_in_numbers(athletes):
    season = athletes[GABRIEL_ALBUQUERQUE]['season']
    assert (season['year'], season['competitions'], season['finals'], season['medals']) == (2026, 6, 6, 3)
    assert season['best_score'] == '65.90'


def test_season_confirmed_by_the_owner(athletes):
    season = athletes[PEDRO_FERREIRA]['season']
    assert (season['year'], season['competitions'], season['finals'], season['best_score']) == (2026, 6, 2, '61.67')


def test_pair_has_the_partner_of_that_day(athletes):
    partners = {item['event']: item['partner']['last'] for item in athletes[PEDRO_FERREIRA]['pairs'] if item['value'] == '3rd'}
    assert partners['World Cup 2026, Cottbus'] == 'Abreu'


def test_button_offers_the_latest_moment(athletes):
    assert athletes[GABRIEL_ALBUQUERQUE]['highlight'] == {'moment': 'record-difficulty', 'button': 'Share the world record'}
    for card in athletes.values():
        if card['highlight']:
            assert card['highlight']['moment'] in {item['id'] for item in card['moments']}


def test_medals_follow_the_order_of_the_owner():
    """European champion, then a medal at an Olympic-qualifying World Cup, then silver or bronze at the Europeans (medal_order.json)."""
    rules = rule_json('share_cards.json') | {'medal_order': rule_json('medal_order.json')}
    europeans = {'event': '2026 Senior European Championships'}
    qualifying = {'event': 'FIG World Cup 2024 - Qualifying OG 2024'}
    ranked = [importance(europeans, 'Individual', 1, rules), importance(qualifying, 'Individual', 2, rules),
              importance(europeans, 'Individual', 2, rules), importance({'event': 'FIG World Cup 2026'}, 'Individual', 1, rules)]
    assert ranked == sorted(set(ranked))
    assert importance({'event': 'The World Games 2025'}, 'Tumbling', 1, rules) == 0
