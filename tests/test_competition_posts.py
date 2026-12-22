"""The post each athlete can share about a competition."""
import sqlite3

import pytest

from stats import common, competition_posts

COTTBUS = 18306
PEDRO_FERREIRA, DIOGO_ABREU, YUSEI_MATSUMOTO = 30376, 23725, 74182


@pytest.fixture(scope='module')
def cottbus(db):
    db.row_factory = sqlite3.Row
    rules = common.rule_json('share_cards.json') | {'medal_order': common.rule_json('medal_order.json')}
    yield competition_posts.posts_of(db, COTTBUS, rules, competition_posts.everybody(db))
    db.row_factory = None


def entry(posts, event, wg_id):
    return next(found for found in posts['events'][event] if found['wg_id'] == wg_id)


def test_the_medal_of_a_pair_belongs_to_both(cottbus):
    one, other = entry(cottbus, 'SYN-Men', PEDRO_FERREIRA), entry(cottbus, 'SYN-Men', DIOGO_ABREU)
    assert one['label'] == other['label'] == 'Bronze medal'
    assert (one['partner']['last'], other['partner']['last']) == ('Abreu', 'Ferreira')
    assert one['text'].startswith("Bronze medal, men's synchronised trampoline with Diogo Abreu.")
    assert 'score' not in one


def test_an_athlete_from_outside_europe_has_a_post(cottbus):
    winner = entry(cottbus, 'TRA-Men', YUSEI_MATSUMOTO)
    assert (winner['label'], winner['value'], winner['score']) == ('World Cup winner', '1st', '63.32')


def test_who_stops_in_qualification_shows_the_score_first(cottbus):
    out = [found for found in cottbus['events']['TRA-Men'] if found['label'] == 'Qualification' and found.get('score')]
    assert out and all(found['first'] == 'score' for found in out)


def test_every_result_of_the_event_has_a_post(db, cottbus):
    rows = db.execute("SELECT count(*) FROM event_results WHERE event_id = ? AND category = 'Men Individual' "
                      'AND coalesce(rank_final, rank_semifinal, rank_qualif) IS NOT NULL', (COTTBUS,)).fetchone()[0]
    assert len(cottbus['events']['TRA-Men']) == rows
