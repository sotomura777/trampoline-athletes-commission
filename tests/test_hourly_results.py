"""Results read while a competition is still running, and the links for the medallists."""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'database/sources/entries'))

import collect  # noqa: E402
import medal_links  # noqa: E402
from storage import Storage  # noqa: E402

SATURDAY, SUNDAY, MONDAY = (date(2027, 5, day) for day in (29, 30, 31))
TUESDAY = date(2027, 6, 1)
BAKU = {'id': 1, 'title': 'World Cup', 'startevent': '2027-05-28', 'endevent': '2027-05-30', 'hasresults': True,
        'city': {'name': 'BAKU', 'country': {'code': 'AZE'}}}


def result(category, name, qualification, final=None):
    return {'age_category': 'Trampoline Senior', 'category': category, 'result_id': name, 'country': 'POR', 'wg_ids': '1', 'gymnasts': name,
            'rank_qualif': qualification, 'rank_final': final}


ROWS = [result('Men Individual', 'A', 2, 1), result('Men Individual', 'B', 1, 2), result('Men Individual', 'C', 9),
        result('Women Individual', 'D', 1)]


def read_on(day, tmp_path, monkeypatch):
    monkeypatch.setattr(collect.official, 'results', lambda event_id: ROWS)
    storage = Storage(tmp_path, tmp_path / 'none.csv', day)
    return collect.collect_results(BAKU, day, storage), [row['gymnasts'] for row in storage.table('results', '2027')]


def test_while_it_runs_only_the_events_with_a_winner_are_read(tmp_path, monkeypatch):
    lines, names = read_on(SATURDAY, tmp_path, monkeypatch)
    assert names == ['A', 'B', 'C']
    assert any('not over' in line for line in lines) and any('only 2 in the final' in line for line in lines)


def test_the_day_after_everything_is_read(tmp_path, monkeypatch):
    lines, names = read_on(MONDAY, tmp_path, monkeypatch)
    assert names == ['A', 'B', 'C', 'D'] and len(lines) == 1


def test_the_robot_looks_every_hour_only_around_a_competition(monkeypatch):
    monkeypatch.setattr(collect, 'upcoming', lambda today: [BAKU])
    looks = {day: bool(collect.running(day)) for day in (date(2027, 5, 27), SATURDAY, SUNDAY, MONDAY, TUESDAY)}
    assert list(looks.values()) == [False, True, True, True, False]


def test_each_medallist_has_a_link_that_opens_with_the_name_chosen():
    person = {'first': 'Pedro', 'last': 'Ferreira', 'country': 'POR'}
    entry = {'wg_id': 30376, 'kind': 'medal', 'value': '3rd', 'event': 'World Cup 2026, Cottbus'}
    out = {'wg_id': 5, 'kind': 'result', 'value': '4th', 'event': 'World Cup 2026, Cottbus'}
    text = medal_links.medal_links({'event_id': 18306, 'athletes': {'30376': person, '5': person}, 'events': {'SYN-Men': [out, entry]}})
    assert '/preview?id=18306&event=SYN-Men&view=after&post=30376' in text and 'post=5)' not in text
