"""The pages of each apparatus: every milestone has its line in the timeline, and the records are the ones of the eras page."""
import csv
import json
import re
import sqlite3

import pytest

from conftest import ROOT
from stats import apparatus

CONTENT = json.loads((ROOT / 'site/data/apparatus.json').read_text(encoding='utf-8'))
RULES = json.loads((ROOT / 'database/rules/apparatus_pages.json').read_text(encoding='utf-8'))
ERA_FILES = {'TRA': 'data.js', 'DMT': 'double-mini.js', 'TUM': 'tumbling.js'}
EUROPEAN_LINE = re.compile(r"T\((\d{4}), 'E',\s*'([^']*)',\s*'([^']*)'\)")


@pytest.fixture(scope='module')
def rows_by_name(db):
    db.row_factory = sqlite3.Row
    yield db
    db.row_factory = None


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
    ('TRA', 'Highest difficulty', 'Women', '16.3', 'Seljan Mahsudova'),
    ('TRA', 'Highest execution', 'Women', '18.3', 'Iana Lebedeva'),
    ('DMT', 'Highest score', 'Women', '27.60', 'Diana Gago'),
    ('TUM', 'Highest difficulty', 'Men', '13.7', 'Mikhail Malkin'),
])
def test_the_records_of_the_eras_page(discipline, name, gender, value, holder):
    best = record(discipline, name, gender)
    assert best['value'] == value and holder in names(best)


def test_titles_of_athletes_without_an_official_profile_count():
    assert names(record('TUM', 'Most European titles', 'Men')) == ['Pascal Eouzan']
    assert names(record('DMT', 'Most European titles', 'Men')) == ['Jorge Pereira', 'Radostin Rachev']
    assert record('TRA', 'Most European titles', 'Women')['value'] == 6


@pytest.mark.parametrize('discipline', ERA_FILES)
def test_the_same_number_of_champions_as_the_eras_page(rows_by_name, discipline):
    """Every European Championships of the eras page is in the count, with as many champions: shared titles too."""
    text = (ROOT / 'site/assets/js/eras' / ERA_FILES[discipline]).read_text(encoding='utf-8')
    champions = apparatus.european_champions(rows_by_name)
    lines = EUROPEAN_LINE.findall(text)
    assert len(lines) > 20
    for year, women, men in lines:
        for gender, winners in (('Women', women), ('Men', men)):
            assert len(champions[discipline, gender, int(year)]) == len(winners.split(' & ')), (year, gender)


def test_no_example_content_is_left():
    page = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    assert 'Placeholder' not in page and 'Main titles' not in page


def test_only_major_competitions_have_records():
    events = [holder.get('event') or '' for page in ('TRA', 'DMT', 'TUM') for one in CONTENT[page]['records']
              for gender in ('Women', 'Men') for holder in one[gender]['holders']]
    assert not [event for event in events if any(word in event for word in ('Cascais', 'Loulé', 'Scalabis', 'Friendship', 'Dutch'))]
