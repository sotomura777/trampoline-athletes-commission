"""The pages of each apparatus: every milestone has its line in the timeline, and the records are of the whole world."""
import csv
import json

import pytest

from conftest import ROOT

CONTENT = json.loads((ROOT / 'site/data/apparatus.json').read_text(encoding='utf-8'))
RULES = json.loads((ROOT / 'database/rules/apparatus_pages.json').read_text(encoding='utf-8'))


def record(discipline, name, gender):
    return next(record for record in CONTENT[discipline]['records'] if record['name'] == name)[gender]


def names(best):
    return [holder['name'] for holder in best['holders']]


def test_every_milestone_has_one_line_in_the_timeline():
    with (ROOT / 'database/sources/facts/history_timeline.csv').open(encoding='utf-8', newline='') as file:
        lines = [(row['date'], row['topic'], row['discipline'], row['confidence']) for row in csv.DictReader(file)]
    for discipline, milestones in RULES['milestones'].items():
        for milestone in milestones:
            wanted = milestone['timeline']
            found = [line for line in lines if line[:3] == (wanted['date'], wanted['topic'], wanted['discipline'])]
            assert found, (discipline, milestone['title'])
            assert all(line[3] != 'low' for line in found), milestone['title']


@pytest.mark.parametrize('discipline, name, gender, value, holder', [
    ('TRA', 'Highest score', 'Men', '67.29', 'Ivan Litvinovich'),
    ('TRA', 'Highest difficulty', 'Men', '24.3', 'Gabriel Albuquerque'),
    ('TRA', 'Highest difficulty', 'Women', '17.1', 'Madaline Davidson'),
    ('TRA', 'Highest execution', 'Women', '18.4', 'Kiko Tanaka'),
    ('DMT', 'Highest score', 'Women', '27.60', 'Diana Gago'),
    ('TUM', 'Highest difficulty', 'Men', '13.7', 'Mikhail Malkin'),
])
def test_the_records_of_the_whole_world(discipline, name, gender, value, holder):
    best = record(discipline, name, gender)
    assert best['value'] == value and holder in names(best)


@pytest.mark.parametrize('discipline, gender, titles, champions', [
    ('TRA', 'Women', 5, ['Irina Karavaeva', 'Judy Wills']),      # Judy Wills has no official profile: 1964 to 1968
    ('TRA', 'Men', 5, ['Alexander Moskalenko']),
    ('DMT', 'Women', 3, ['Kylie Walker', 'Lina Sjoeberg']),
    ('DMT', 'Men', 5, ['Mikhail Zalomin']),
    ('TUM', 'Women', 5, ['Fangfang Jia']),
    ('TUM', 'Men', 3, ['Song Yang']),
])
def test_world_titles(discipline, gender, titles, champions):
    """The individual titles of the published lists of the World Championships, checked against a second source on 22 December 2026."""
    best = record(discipline, 'Most world titles', gender)
    assert (best['value'], sorted(names(best))) == (titles, sorted(champions))


def test_no_example_content_is_left():
    page = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    assert 'Placeholder' not in page and 'Main titles' not in page


def test_only_major_competitions_have_records():
    events = [holder.get('event') or '' for page in ('TRA', 'DMT', 'TUM') for one in CONTENT[page]['records']
              for gender in ('Women', 'Men') for holder in one[gender]['holders']]
    assert not [event for event in events if any(word in event for word in ('Cascais', 'Loulé', 'Scalabis', 'Friendship', 'Dutch'))]
