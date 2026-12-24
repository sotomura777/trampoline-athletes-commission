"""The facts of /feats against new results: what is counted, and what the owner is told when a fact is beaten.

No test asks that every fact still holds: the results that beat one must be able to go in before its text changes.
"""
import sqlite3
import sys

import pytest

from stats import common, fact_watch, feats

sys.path.insert(0, str(common.ROOT / 'tools'))
import fact_news  # noqa: E402

WATCHES = {watch['id']: watch for watch in common.rule_json(fact_watch.RULES)['watches']}
SAID = common.rule_json(fact_watch.SAID)
FACTS = {row['id']: row for row in feats.read_facts()}
WORLDS_2026 = 18189
LITVINOVICH, PESO, ALBUQUERQUE, PADILLA = '67041', 'Vasco Peso', 'Gabriel Albuquerque', '45917'
IN_WORDS = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 9: 'nine', 11: 'eleven', 14: 'fourteen', 15: 'fifteen'}


@pytest.fixture
def copy(db):
    """A database to change, with nothing after 2026: the results of the next years do not change these tests."""
    changed = sqlite3.connect(':memory:')
    db.backup(changed)
    changed.row_factory = sqlite3.Row
    changed.execute("DELETE FROM event_results WHERE start > '2026-12-31'")
    changed.execute('DELETE FROM performances WHERE year > 2026')
    yield changed
    changed.close()


def count(db, name):
    return fact_watch.count(WATCHES[name], fact_watch.Data(db))


def test_every_watch_has_a_fact_of_the_page_and_the_count_of_its_text():
    shown = {fact['id'] for fact in feats.collect(common.rule_json('feats.json'))['facts']}
    panels = {f"{fact_news.BODY}{panel['id']}" for panel in common.rule_json('body_facts.json')['panels']}
    assert {watch['fact'] for watch in WATCHES.values()} <= shown | panels
    assert list(SAID) == list(WATCHES)


@pytest.mark.parametrize('name', [
    'difficulty-men-since-2025', 'difficulty-women-since-2025', 'difficulty-dmt-men', 'difficulty-dmt-women', 'difficulty-tum-women',
    'ten-list', 'row-men-trampoline', 'podiums-in-a-row', 'most-world-golds', 'most-world-medals', 'most-european-medals',
    'individual-titles-by-country', 'world-and-european', 'three-titles-at-once', 'olympic-by-country', 'closest-final',
    'comeback-ganchinho', 'comeback-padilla', 'wang-nine-finals', 'most-worlds', 'china-eleven-in-a-row', 'countries-with-medals',
    'por-world-medals', 'por-seven-titles', 'por-european-titles', 'por-twelve-worlds', 'por-all-around'])
def test_the_text_says_the_number_that_was_counted(name):
    value, row = SAID[name]['value'], FACTS[WATCHES[name]['fact']]
    text = ' '.join((row['title_en'], row['fact_en'], row['detail_en'])).lower()
    assert str(value) in text or IN_WORDS.get(value, 'no word') in text


def test_the_worlds_of_2026_changed_the_facts_they_should(copy):
    names = ('three-titles-at-once', 'world-and-european', 'por-seven-titles', 'wang-nine-finals')
    after = {name: count(copy, name) for name in names}
    copy.execute('DELETE FROM event_results WHERE event_id = ?', (WORLDS_2026,))
    before = {name: count(copy, name) for name in names}
    assert (before['three-titles-at-once']['value'], after['three-titles-at-once']['value']) == (3, 4)
    assert LITVINOVICH in after['three-titles-at-once']['who'] and LITVINOVICH not in before['three-titles-at-once']['who']
    assert (before['por-seven-titles']['value'], after['por-seven-titles']['value']) == (6, 7)
    assert (before['wang-nine-finals']['value'], after['wang-nine-finals']['value']) == (8, 9)
    lines = fact_news.differences(before['world-and-european'], after['world-and-european'])
    assert 'Contagem: 6 (antes 4)' in lines[0] and PESO in lines[1]


def test_a_record_that_falls_is_told_with_the_text_of_the_page(copy, monkeypatch):
    copy.execute("""INSERT INTO performances(wg_id, discipline, gender, year, date, event, city, phase, compulsory, difficulty, one_source)
        VALUES (?, 'TRA', 'Men', 2026, '2026-12-20', 'World Cup', 'BAKU', 'final', 0, 25.1, 0)""", (int(PADILLA),))
    name = 'difficulty-men-since-2025'
    said = {name: {'value': 24.3, 'who': {'68540': ALBUQUERQUE}}}
    rules = common.rule_json
    monkeypatch.setattr(common, 'rule_json', lambda file: said if file == fact_watch.SAID else rules(file))
    text = fact_news.report(fact_watch.news(copy, [name]))
    assert 'Contagem: 25,1 (antes 24,3)' in text and 'Agora: Ruben Padilla' in text and f'Deixa de estar: {ALBUQUERQUE}' in text
    assert FACTS[name]['fact_pt'] in text


def test_without_news_nothing_is_said():
    assert fact_news.report([]) == ''


def test_the_reserves_of_a_team_have_no_medal(copy):
    """Owner, 22 December 2026: Comfort Yeates was not in the final of the team all-around of 2022."""
    winners = count(copy, 'three-golds-one-worlds')['who'].values()
    assert len(winners) == 12 and not any('Yeates' in name for name in winners)
