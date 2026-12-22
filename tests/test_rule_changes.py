"""The timeline of /rules: every choice has its line in the researched timeline, and the changes the owner knows are there."""
import pytest

from stats import rule_changes


@pytest.fixture(scope='module')
def content():
    return rule_changes.collect()


def changes_of(content, discipline):
    return [content['changes'][place] for period in content['disciplines'][discipline] for place in period['changes']]


@pytest.mark.parametrize('discipline, years, words', [
    ('TRA', '2011', 'Time of flight now counts'),
    ('TRA', '2017', 'Where you land now counts'),
    ('TRA', '1981 to 2016', 'Clean jumping gains weight'),
    ('DMT', '2022', 'execution goes from 30 to 20'),
    ('TUM', '2022', 'A second final'),
    ('SYN', '1987 to 2016', 'Jumping at the same time'),
])
def test_known_changes(content, discipline, years, words):
    assert any(change['years'] == years and words in change['easy'] for change in changes_of(content, discipline))


def test_a_change_of_one_discipline_is_not_told_in_another(content):
    assert not any('Time of flight now' in change['easy'] for change in changes_of(content, 'TUM'))


def test_newest_first_and_every_change_has_a_place(content):
    shown = set()
    for discipline in rule_changes.DISCIPLINES:
        years = [int(change['years'][:4]) for change in changes_of(content, discipline)]
        assert years == sorted(years, reverse=True)
        shown |= {place for period in content['disciplines'][discipline] for place in period['changes']}
    assert shown == set(range(len(content['changes'])))


def test_every_change_says_where_it_was_read(content):
    assert all(change['sources'] and change['checked'] for change in content['changes'])


def test_names_of_our_files_are_not_shown(content):
    assert not any('.csv' in source['name'] for change in content['changes'] for source in change['sources'])


def test_a_choice_without_its_line_is_refused():
    with pytest.raises(ValueError):
        rule_changes.line_of({'easy': 'x', 'timeline': {'date': '1900', 'topic': 'format', 'discipline': 'TRA'}}, [])


def test_two_documents_of_one_publisher_have_a_number():
    rules = {'source_names': {'a.org': 'A'}, 'result_books': 'Books'}
    found = rule_changes.sources_of('https://a.org/1 ; https://a.org/2 ; results.csv (page 3)', rules)
    assert [source['name'] for source in found] == ['A (1)', 'A (2)', 'Books']
