"""Places printed in published lists: the World Cup stages of 1993-2013 and the games and continental championships outside Europe.

Read from database/sources/places/. Where a competition is here, its places come from here and never from its exercises.
Table `listed_places`: one row per place, as printed. Left out: juniors, disputed places, competitions beside the World Cup that are not
part of the series, and the trampoline of Odense 2011, where only the sum of the qualification and the final is known: nobody knows who
had the medals.
"""
from collections import defaultdict

import pandas as pd

EVENTS = {'TRA': 'Individual', 'SYN': 'Synchro', 'DMT': 'Double-Mini', 'TUM': 'Tumbling'}
TEAMS = {'TRA': 'Team Trampoline', 'DMT': 'Team Double-Mini', 'TUM': 'Team Tumbling'}
NOT_MAJOR = 'Other international competition'
FINALS = ('final', 'final 2', 'final 1')   # final 2 decides the first places, final 1 the others
PHASES = (*FINALS, 'qualification')
COLUMNS = ['event_id', 'discipline', 'gender', 'kind', 'phase', 'rank', 'name', 'country', 'score', 'wg_ids', 'status', 'source']


def read_place_lists(folder):
    files = [pd.read_csv(path, dtype=str, keep_default_na=False) for path in sorted(folder.glob('*.csv'))]
    places = pd.concat(files, ignore_index=True).fillna('')
    counted = (places.level != 'junior') & (places.status != 'disputed') & (places.event_type != NOT_MAJOR) & places.phase.isin(PHASES)
    places = places[counted & (places['rank'] != '')].copy()
    places['year'] = places.year.astype(int)
    places['rank'] = places['rank'].astype(int)
    places['score'] = pd.to_numeric(places.score.replace('', None)).astype(object).where(places.score != '', None)
    return places


def category_of(row):
    return f'{row.gender} {TEAMS[row.discipline] if row.kind == "team" else EVENTS[row.discipline]}'


def places_in_list(rows):
    """(places, status) of each athlete with an official number. places: as in book_places.places_of_event."""
    decided = defaultdict(int)   # how many places of each event the second final decided
    for row in rows:
        decided[category_of(row)] += row.phase == 'final 2'
    found = defaultdict(dict)
    for row in rows:
        if row.phase == 'final 1' and row.rank <= decided[category_of(row)]:
            continue
        kind = 'final' if row.phase in FINALS else 'qualification'
        for wg_id in filter(None, row.wg_ids.split('|')):
            found[category_of(row), int(row.kind == 'team'), int(wg_id), row.country][kind] = row
    for key, phases in found.items():
        numbers = [value for kind in ('final', 'qualification')
                   for value in ((phases[kind].rank, phases[kind].score) if kind in phases else (None, None))]
        yield (*key, *numbers), (phases.get('final') or phases['qualification']).status
