"""What each athlete or pair did before a competition: places, scores and meetings with the others.

A competitor is one athlete, or one pair in synchronised, written as the ids of its members in order: "48248" or "42672|31144".
"""
import json
from collections import defaultdict, namedtuple
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORM = json.loads((ROOT / 'database/rules/form.json').read_text(encoding='utf-8'))
CATEGORY = {'TRA': 'Individual', 'SYN': 'Synchro', 'TUM': 'Tumbling', 'DMT': 'Double-Mini'}

Result = namedtuple('Result', 'event_id start event city host competitor names country qualification semifinal final final_score scores')
Place = namedtuple('Place', 'event_id start event city place score reached_final')


def competitor_of(wg_ids):
    return '|'.join(sorted(str(wg_ids).split('|'), key=int))


def display_name(name):
    """ "PERZAMANOS Zak" -> "Zak Perzamanos". Last names come first and in capitals."""
    words = name.split()
    count = 1
    while count < len(words) - 1 and words[count] == words[count].upper():
        count += 1
    return ' '.join(words[count:] + [capital(word) for word in words[:count]])


def capital(word):
    """ "MCKENNA" -> "McKenna". """
    return f'Mc{word[2:].title()}' if word.startswith('MC') and len(word) > 4 else word.title()


def results_of(db, discipline, gender, before=None, since=None, event_id=None):
    """Senior results of one event of the sport, without those who entered and did not jump."""
    rows = db.execute('''
        SELECT event_id, start, event, city, host, wg_ids, gymnasts, country, rank_qualif, rank_semifinal, rank_final,
               score_qualif, score_semifinal, score_final FROM event_results
        WHERE level = 'senior' AND category = ? AND wg_ids IS NOT NULL
          AND start < ? AND start >= ? AND (? IS NULL OR event_id = ?)
          AND COALESCE(rank_qualif, rank_semifinal, rank_final) IS NOT NULL
        ORDER BY start, event_id''', (f'{gender} {CATEGORY[discipline]}', before or '9999', since or '', event_id, event_id)).fetchall()
    return [Result(*row[:5], competitor_of(row[5]), row[6], *row[7:11], row[13], [score for score in row[11:] if score]) for row in rows]


def places_of(results):
    """competitor -> its place at each competition, oldest first. Finalists first, then semifinalists, then the others."""
    events = defaultdict(list)
    for result in results:
        events[result.start, result.event_id].append(result)
    places = defaultdict(list)
    for key in sorted(events, key=lambda one: (one[0], str(one[1]))):   # some competitions have no official number
        ranked = sorted(events[key], key=lambda r: (r.final or 999, r.semifinal or 999, r.qualification or 999))
        for position, r in enumerate(ranked, 1):
            place = int(r.final) if r.final else position
            best = max(r.scores, default=None)
            places[r.competitor].append(Place(r.event_id, r.start, r.event, r.city, place, best, bool(r.final)))
    return places


def points(place):
    return FORM['points'].get(str(place), max(0, 31 - place))


def form_of(places):
    """Average points of the last competitions. Competitions missing count as zero, so one good day is not a good season."""
    last = places[-FORM['competitions']:]
    return round(sum(points(item.place) for item in last) / FORM['competitions'], 1)


def window_start(day):
    """The first day of the months that count before a competition."""
    end = date.fromisoformat(day)
    months = end.year * 12 + end.month - 1 - FORM['window_months']
    return date(months // 12, months % 12 + 1, min(end.day, 28)).isoformat()


def meetings(one, other):
    """Competitions where both were, as (wins of the first, wins of the second)."""
    others = {item.event_id: item.place for item in other}
    both = [(item.place, others[item.event_id]) for item in one if item.event_id in others]
    return sum(a < b for a, b in both), sum(b < a for a, b in both)
