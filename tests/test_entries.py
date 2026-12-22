"""Reading the official entry lists: rows as they really are in the lists of 2026."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'database/sources/entries'))

import athletes  # noqa: E402
import european_entries  # noqa: E402
import official  # noqa: E402
import pdf_words  # noqa: E402
import registration_tables  # noqa: E402
import starting_order  # noqa: E402
from pdf_words import Word  # noqa: E402
from storage import Storage  # noqa: E402

HEADINGS = [Word('TRA', 440, 150), Word('Men', 440, 130), Word('Ind', 440, 110), Word('TRA', 490, 150), Word('Men', 490, 130),
            Word('Syn', 490, 110)]


def row(y, *cells):
    return [Word(text, x, y) for text, x in cells]


def read(monkeypatch, *rows):
    monkeypatch.setattr(pdf_words, 'pages_of', lambda path: [HEADINGS + [word for line in rows for word in line]])
    return registration_tables.read_nominative('list.pdf')


def test_numbers_go_under_their_heading(monkeypatch):
    entries, problems = read(monkeypatch, row(200, ('1', 60), ('POR', 80), ('14263', 120), ('FERREIRA', 180), ('Pedro', 300),
                                              ('1997', 400), ('2', 441), ('1', 489)))
    assert problems == []
    assert [(entry['discipline'], entry['gender'], entry['entry']) for entry in entries] == [('TRA', 'Men', '2'), ('SYN', 'Men', '1')]
    assert entries[0]['lastname'] == 'FERREIRA' and entries[0]['firstname'] == 'Pedro'


def test_swapped_year_and_licence_are_read_and_reported(monkeypatch):
    """Cottbus 2026, row 43: the official list has the year of Greta Steinbrenner in the place of her licence."""
    entries, problems = read(monkeypatch, row(200, ('1', 60), ('GER', 80), ('2009', 120), ('STEINBRENNER', 180), ('Greta', 300),
                                              ('50843', 400), ('3', 441)))
    assert entries[0]['year_of_birth'] == '2009' and entries[0]['licence'] == '50843'
    assert len(problems) == 1 and 'swapped' in problems[0]


def test_a_row_that_was_not_read_is_reported(monkeypatch):
    first = row(200, ('1', 60), ('AUT', 80), ('23366', 120), ('WIZANI', 180), ('Benny', 300), ('2001', 400), ('1', 441))
    third = row(240, ('3', 60), ('AUT', 80), ('23380', 120), ('FROESCHL', 180), ('Niklas', 300), ('1997', 400), ('2', 441))
    _, problems = read(monkeypatch, first, third)
    assert problems == ['row 2 of the official list was not read or appears twice']


def test_a_file_without_a_table_is_an_error(monkeypatch):
    with pytest.raises(ValueError):
        read(monkeypatch)


ORDER = '''
          SYN M - Group 2
           #     Lic. ID    NAME            First Name     NF
           7      7045 ABREU                Diogo          POR
                 14263 FERREIRA             Pedro
          IND Men - Group 1
           1 KAZ      41494 TUMAKOV         Nikita
'''


def test_starting_order_gives_group_place_and_pair():
    first, second, third = starting_order.rows_of(ORDER)
    assert (first['group'], first['start'], first['country']) == (2, 7, 'POR')
    assert (second['group'], second['start'], second['country'], second['name']) == (2, 7, 'POR', 'FERREIRA Pedro')
    assert (third['discipline'], third['group'], third['country'], third['name']) == ('TRA', 1, 'KAZ', 'TUMAKOV Nikita')
    pair = starting_order.as_entries([first, second], [])
    assert pair[0]['entry'] == pair[1]['entry']


def test_european_list_keeps_seniors_only(monkeypatch):
    text = ("447       POR    Trampoline Individual Man SEN gymnast 4                 FERREIRA                Pedro\n"
            "448       POR    Trampoline Men's Pair Synchronized SEN gymnast 2        FERREIRA                Pedro\n"
            "449       POR    Tumbling Individual Girl JUN gymnast 4                  EXAMPLE                 Junior\n")
    monkeypatch.setattr(pdf_words, 'text_of', lambda path: text)
    entries, _ = european_entries.read_nominative('list.pdf')
    assert [(entry['discipline'], entry['gender']) for entry in entries] == [('TRA', 'Men'), ('SYN', 'Men')]


def test_the_right_pedro_ferreira_is_found():
    """Two athletes share the name: the owner, born in 1997 (30376), and another born in 2004 (82953)."""
    index = athletes.AthleteIndex.from_files()
    entry = {'country': 'POR', 'lastname': 'FERREIRA', 'firstname': 'Pedro', 'gender': 'Men', 'year_of_birth': '1997'}
    assert index.identify([entry]) == [] and entry['wg_id'] == '30376'
    entry['year_of_birth'] = ''
    assert index.identify([entry]) == [] and entry['wg_id'] == '30376'


def test_the_last_version_of_a_list_is_the_one_read():
    files = [('04_Nominative Registrations', 'a'), ('04_Nominative Registrations_revised 20261012', 'b'), ('05_Starting Order', 'c'),
             ('06_Work Plan', 'd')]
    lists = official.lists_of(files)
    assert lists['nominative']['url'] == 'b' and lists['starting_order']['url'] == 'c' and len(lists) == 2


def test_who_came_in_and_who_went_out(tmp_path):
    event = {'id': 1, 'startevent': '2027-05-28'}
    entry = {'country': 'POR', 'firstname': 'A', 'discipline': 'TRA', 'gender': 'Men', 'entry': '1'}
    storage = Storage(tmp_path, tmp_path / 'none.csv')
    assert storage.save_entries(event, [{**entry, 'lastname': 'ONE', 'wg_id': '1'}]) == ([], [])
    came_in, went_out = storage.save_entries(event, [{**entry, 'lastname': 'TWO', 'wg_id': '2'}])
    assert came_in == ['TWO A (POR), TRA Men'] and went_out == ['ONE A (POR), TRA Men']
    storage.write()
    assert len((tmp_path / 'entries/changes_2027.csv').read_text(encoding='utf-8').splitlines()) == 3
