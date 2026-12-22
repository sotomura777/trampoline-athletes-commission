"""The open questions of /questions: every doubt is still a doubt in the data, and every missing sheet is still missing."""
import re

import pytest

from stats import common, open_questions

RULES = common.rule_json('open_questions.json')
CONTENT = open_questions.collect(RULES)


def test_every_question_has_an_id_of_its_own():
    ids = open_questions.open_ids(CONTENT)
    assert ids and len(ids) == len(set(ids))
    assert all(re.fullmatch(r'[a-z0-9_-]+', one) for one in ids)


def test_the_sheets_come_from_the_lists_of_competitions():
    cities = {(sheet['city'], sheet['year']) for sheet in CONTENT['without_results']}
    assert len(CONTENT['without_results']) == 18 and ('Almada', 1997) in cities
    totals = {(sheet['name'], sheet['city'], sheet['year']) for sheet in CONTENT['totals_only']}
    assert len(totals) == 12
    assert {('World Cup', 'Coimbra', 2016), ('World Cup', 'Loulé', 2017), ('World Games', 'Cali', 2013)} <= totals


def test_a_stage_without_results_has_none_in_the_database(db):
    known = {(city, int(year)) for city, year in db.execute("SELECT DISTINCT city, year FROM exercises WHERE event_type LIKE 'World Cup%'")}
    assert not known & {(sheet['city'], sheet['year']) for sheet in CONTENT['without_results']}


@pytest.mark.parametrize('question, name, year', [
    ('worlds-2001-synchro', 'Marques', 2001), ('worlds-1970-synchro', 'Dinkelmann', 1970), ('world-cup-final-1993', 'Kubicka', 1993),
    ('worlds-1998-synchro', 'Nakata', 1998)])
def test_the_doubt_is_marked_in_the_source(question, name, year):
    """The day a source is settled this fails: move the question to `solved` in the rules."""
    folder = common.ROOT / 'database/sources/history'
    lines = [line for path in folder.glob('*.csv') for line in path.read_text(encoding='utf-8').splitlines()]
    assert question in {one['id'] for one in CONTENT['two_names']}
    assert any(line.startswith(f'{year},') and name in line and ',disputed,' in line for line in lines)


def test_two_names_are_two_versions_with_their_source():
    for question in CONTENT['two_names']:
        answers = [side['answer'] for side in question['sides']]
        assert len(set(answers)) == 2
        assert all(side['says'] and side['source'].startswith('http') for side in question['sides'])


def test_a_solved_question_leaves_the_open_ones():
    solved = {'id': 'wc_19970524_almada', 'question': 'Who won in Almada?', 'answer': 'Found.', 'thanks': ''}
    content = open_questions.collect(RULES | {'solved': [solved]})
    assert solved['id'] not in open_questions.open_ids(content)
    assert content['solved'] == [solved]
