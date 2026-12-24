"""The feats of /feats: what is shown, and the numbers of the drawings against the database."""
import re

import pytest

from stats import common, feats

RULES = common.rule_json('feats.json')
SITE = feats.collect(RULES)
DRAWN = {feat['id']: feat for feat in SITE['drawn']}
GANCHINHO, ZALOMIN, JIA, DONG = 18104, 23617, 35000, 24785
WORLD_TITLES = '''SELECT DISTINCT h.year FROM history_places p JOIN history_competitions h USING(history_id)
    JOIN history_members m USING(place_id)
    WHERE h.family = 'World Championships' AND p.kind = 'individual' AND p.discipline = 'TRA' AND p.rank = 1 AND m.name LIKE ?
    ORDER BY h.year'''


def years_of(name):
    return next(person['years'] for person in DRAWN['most-individual-world-titles']['people'] if person['name'] == name)


def years_in(db, query, *values):
    return [int(year) for year, in db.execute(query, values)]


def test_only_confirmed_facts_are_shown():
    shown = {fact['id'] for fact in SITE['facts']}
    rows = {row['id']: row for row in feats.read_facts()}
    assert len(shown) == len(SITE['facts']) == 142
    assert all(rows[fact_id]['status'] != 'one_source' for fact_id in shown)


def test_the_scope_changes_in_one_place():
    europe = feats.collect(RULES | {'scope': 'europe'})
    rows = {row['id']: row for row in feats.read_facts()}
    assert len(europe['facts']) == 98   # the facts about countries stay
    assert all(rows[fact['id']]['european'] != 'no' for fact in europe['facts'])
    assert 'closest-final' not in {feat['id'] for feat in europe['drawn']}


def test_every_drawing_and_jump_has_its_fact():
    shown = {fact['id'] for fact in SITE['facts']}
    assert [feat['id'] for feat in SITE['drawn']] == [feat['id'] for feat in RULES['drawn']]
    jumps = [jump['id'] for deck in RULES['jumps'].values() for jump in deck]
    assert set(jumps) <= shown and len(jumps) == len(set(jumps))
    assert not set(jumps) & set(DRAWN)


def test_a_jump_is_in_the_deck_of_its_discipline():
    facts = {fact['id']: fact for fact in SITE['facts']}
    for discipline, deck in SITE['jumps'].items():
        assert all(discipline in facts[jump['id']]['disciplines'] for jump in deck)


def test_an_estimate_says_so():
    assert {fact['id'] for fact in SITE['facts'] if fact.get('estimated')} == set(RULES['estimates'])


def test_every_fact_has_a_source():
    for fact in SITE['facts']:
        assert fact['source']['name'] and re.match('https?://', fact['source'].get('url', 'https://'))


@pytest.mark.parametrize('name', ['Judy Wills', 'Irina Karavaeva', 'Alexander Moskalenko'])
def test_five_world_titles_on_the_trampoline(db, name):
    assert years_in(db, WORLD_TITLES, f'%{name.split()[1]}') == years_of(name)


def test_five_world_titles_on_double_mini_and_tumbling(db):
    double_mini = '''SELECT c.year FROM results r JOIN competitions c USING(competition_id)
        WHERE r.wg_id = ? AND c.family = 'World Championships' AND r.category = 'Men Double-Mini' AND r.rank_final = 1 ORDER BY c.year'''
    tumbling = '''SELECT DISTINCT year FROM exercises WHERE wg_id = ? AND event LIKE '%World Championships%'
        AND discipline = 'TUM' AND phase = 'final' AND rank = '1' ORDER BY year'''
    assert years_in(db, double_mini, ZALOMIN) == years_of('Mikhail Zalomin')
    assert years_in(db, tumbling, str(JIA)) == years_of('Jia Fangfang')


def test_ganchinho_from_23rd_to_european_champion(db):
    places = db.execute('''SELECT rank_qualif, rank_final FROM results JOIN competitions USING(competition_id)
        WHERE wg_id = ? AND year = 2018 AND name LIKE '%European Championships%' AND category = 'Men Individual' ''',
        (GANCHINHO,)).fetchone()
    rounds = {step['round']: step['place'] for step in DRAWN['comeback-ganchinho']['rounds']}
    assert places == (rounds['Qualification'], rounds['Final']) == (23, 1)


def test_the_world_final_decided_by_one_hundredth(db):
    podium = db.execute('''SELECT DISTINCT CAST(rank AS INTEGER), score FROM exercises
        WHERE year = 2023 AND discipline = 'TRA' AND gender = 'Men' AND event LIKE '%World Championships%' AND level = 'senior'
        AND phase = 'final' AND CAST(rank AS INTEGER) <= 3 ORDER BY 1''').fetchall()
    assert [score for _, score in podium] == [place['score'] for place in DRAWN['closest-final']['places']]


def test_dong_dong_won_fifteen_of_sixteen(db):
    places = db.execute('''SELECT c.year, c.family, r.rank_final FROM results r JOIN competitions c USING(competition_id)
        WHERE r.wg_id = ? AND r.category = 'Men Individual' AND c.year BETWEEN 2009 AND 2012''', (DONG,)).fetchall()
    assert len(places) == 16
    assert [place for place in places if place[2] != 1] == [(2011, 'World Championships', 2)]


@pytest.mark.parametrize('gender, mark, best', [
    ('Women', 'score', (1999, 'World Championships', 'final', '2', 40.0)),   # Oxana Tsyhuleva
    ('Men', 'difficulty', (1991, 'European Championships', 'final', '2', 14.6)),   # Dimitri Polyarush
])
def test_the_best_marks_of_the_scoring_used_until_2000(db, gender, mark, best):
    assert db.execute(f'''SELECT year, event, phase, rank, {mark} FROM exercises WHERE discipline = 'TRA' AND gender = ?
        AND entry = 'individual' AND year <= 2000 ORDER BY {mark} DESC LIMIT 1''', (gender,)).fetchone() == best


def test_a_place_in_the_final_by_the_country_limit_is_not_a_comeback(db):
    # Owner, 24 December 2026: 9th in the semifinal of the 2023 Worlds went in as 8th, because China had three athletes in front
    countries = [country for country, in db.execute('''SELECT country FROM exercises WHERE year = 2023 AND discipline = 'TRA'
        AND gender = 'Women' AND level = 'senior' AND event LIKE '%World Championships%' AND phase = 'qualification 2'
        ORDER BY CAST(rank AS INTEGER) LIMIT 9''')]
    assert countries.count('CHN') == 3 and countries[8] == 'GBR'
    assert 'comeback-page' not in {row['id'] for row in feats.read_facts()}


@pytest.mark.parametrize('category, medals', [
    ('Men Double-Mini', {(21625, 2001, 1), (29190, 2009, 1), (29190, 2010, 1)}),   # Nuno and André Lico
    ('Mixed Synchro', {(62718, 2025, 3), (62718, 2026, 2), (70047, 2025, 3), (70047, 2026, 2)}),   # the Mahsudovs
    ('Women Team Double-Mini', {(23280, 2011, 2), (23281, 2011, 2)}),   # the Robalo twins
    ('Women Team Tumbling', {(77585, 2025, 3), (77585, 2026, 2), (86176, 2025, 3), (86176, 2026, 2)}),   # the Renders twins
])
def test_the_medals_of_brothers_and_sisters(db, category, medals):
    ids = sorted({wg_id for wg_id, _, _ in medals})
    found = db.execute(f'''SELECT wg_id, year, rank_final FROM v_medals_senior WHERE family = 'World Championships' AND category = ?
        AND wg_id IN ({','.join('?' * len(ids))})''', (category, *ids))
    assert {tuple(int(value) for value in row) for row in found} == medals


def test_of_the_families_only_brothers_and_sisters_are_shown():
    families = {row['id'] for row in feats.read_facts() if row['topic'] == 'families'}
    assert families == {'fam-harder', 'fam-mahsudov', 'fam-twins', 'fam-lico'}
