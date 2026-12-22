"""What the athlete page shows besides the results: completed routines, series titles, recent form and places lost to the country limit.

Every function returns {wg_id: rows} for the athletes of the whole world. The page of today reads the rows by position, so they are lists.
"""
import re
import unicodedata
from collections import defaultdict

from database.record_periods import in_words

FORM_LENGTH = 5
PERIOD_TYPES = {'year': 'y', 'cycle': 'c', 'all time': 'a'}
PHASES = (('rank_final', 'final', 'score_final'), ('rank_semifinal', 'semifinal', 'score_semifinal'),
          ('rank_qualif', 'qualification', 'score_qualif'))
WORDS_LEFT_OUT = re.compile(r'^\d+(st|nd|rd|th) |FIG |Trampoline Gymnastics |Trampoline & Tumbling |Senior ')
# names the automatic match cannot resolve: two athletes are called Pedro Ferreira (this one was born in 1997), and a spelling variant
SERIES_NAMES = {'FERREIRA Pedro': [30376], 'BLADTCEVA Anzhela': [60210]}


def short_name(event):
    return WORDS_LEFT_OUT.sub('', event).strip()


def letters(text):
    plain = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', plain)


def completed_routines(db):
    """Trampoline: by year, by Olympic cycle and of the whole career, then the average of each period of the rules."""
    found = defaultdict(list)
    for row in db.execute("""SELECT wg_id, period_type, period, routines, completed_routines, hit_rate_pct, avg_total_completed
            FROM v_efficiency_major WHERE wg_id IS NOT NULL AND discipline = 'TRA' ORDER BY period"""):
        wg_id, period_type, *numbers = row
        found[int(wg_id)].append([PERIOD_TYPES[period_type], *numbers])
    for wg_id, period, routines, average in db.execute("""SELECT wg_id, period, completed_routines, average
            FROM average_by_period WHERE discipline = 'TRA' ORDER BY period"""):
        found[wg_id].append(['p', in_words(period), routines, average])
    return dict(found)


def series_winners(db):
    """The ranking of the series has names and no number: a name that fits no athlete, or more than one, is left out."""
    same_name = defaultdict(list)
    for wg_id, first, last in db.execute('SELECT wg_id, firstname, lastname FROM athletes'):
        same_name[letters(last or '') + '|' + letters(first or '')].append(wg_id)
    for season, category, names in db.execute("""SELECT season, category, gymnast FROM world_cup_series_top3
            WHERE rank = 1 AND season NOT LIKE '%as of%'"""):
        for name in names.split(' / '):
            words = name.split(' ')
            last, first = (''.join(word for word in words if word.isupper() == upper) for upper in (True, False))
            athletes = SERIES_NAMES.get(name, same_name.get(letters(last) + '|' + letters(first), []))
            if len(athletes) == 1:
                yield int(athletes[0]), season, category


def series_titles(db):
    """First of the World Ranking of a season or, until 2008, winner of the World Cup Final. A third value: only one source says it."""
    found = defaultdict(list)
    for wg_id, season, category in series_winners(db):
        found[wg_id].append([season, category])
    for wg_id, year, category, status in db.execute('SELECT wg_id, year, category, status FROM world_cup_titles ORDER BY year DESC'):
        found[wg_id].append([f'{year} Final', category] + ([1] if status == 'one_source' else []))
    return dict(found)


def left_out_by_country_limit(db):
    found = defaultdict(list)
    for year, event, category, phase, members, rank in db.execute("""SELECT year, event, category, phase_missed, wg_ids, rank_before
            FROM left_out_by_country_limit WHERE wg_ids IS NOT NULL ORDER BY date"""):
        for member in str(members).split('|'):
            found[int(member)].append([year, short_name(event), category, phase, rank])
    return dict(found)


def recent_form(db):
    """The last senior competitions of each athlete, individual events only, newest first, with the place of the last phase reached."""
    found = defaultdict(list)
    columns = ', '.join(f'{rank}, {score}' for rank, _, score in PHASES)
    for member, start, event, city, *marks in db.execute(f"""SELECT wg_ids, start, event, city, {columns} FROM event_results
            WHERE level = 'senior' AND category NOT LIKE '%Team%' AND category NOT LIKE '%Synchro%' AND wg_ids NOT LIKE '%|%'
            ORDER BY start DESC"""):
        form = found[int(member)]
        for (_, phase, _), rank, score in zip(PHASES, marks[::2], marks[1::2]):
            if rank is not None and len(form) < FORM_LENGTH:
                shown = None if score is None else round(float(score), 2)
                form.append([start, short_name(event), city.title(), int(rank), phase, shown])
                break
    return {wg_id: form for wg_id, form in found.items() if form}


def collect(db):
    """EF, WS, QT and RF are the names these rows have in site/data/athletes.js."""
    return {'EF': completed_routines(db), 'WS': series_titles(db), 'QT': left_out_by_country_limit(db), 'RF': recent_form(db)}
