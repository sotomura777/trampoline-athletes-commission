"""Careers: ages, years between medals, competitions of one athlete and the runs that are still going on.

An age is the year of the competition less the year of birth, only for the athletes whose year of birth is known.
"""
from collections import defaultdict

from stats.fact_watch.titles import chosen, longest, reached

FINAL = tuple(range(1, 9))
TITLES = {'World Championships': 'worlds', 'Olympic Games': 'olympics'}


def ages(data, finals):
    return [(final.year - data.names.born[who], who) for final in finals for who in final.members if who in data.names.born]


def oldest(data, where, places=(1,)):
    found = ages(data, chosen(data, where, places))
    most = max(age for age, _ in found)
    return most, {who: data.names.label(who) for age, who in found if age == most}


def youngest(data, where, places=(1,)):
    found = ages(data, chosen(data, where, places))
    least = min(age for age, _ in found)
    return least, {who: data.names.label(who) for age, who in found if age == least}


def years_between(data, where, places=(1,)):
    """Between the first and the last medal of a career."""
    years = defaultdict(set)
    for final in chosen(data, where, places):
        for who in final.members:
            years[who].add(final.year)
    return longest({who: max(own) - min(own) for who, own in years.items()}, data)


def editions(data, event_type, country=None):
    """{athlete: years} at the senior competitions of this type, in any event and any place."""
    found = defaultdict(set)
    for row in data.db.execute("SELECT DISTINCT year, wg_id FROM exercises WHERE event_type = ? AND level = 'senior' AND wg_id <> ''",
                               (event_type,)):
        for who in row['wg_id'].split('|'):
            found[who].add(row['year'])
    for final in chosen(data, {'family': [TITLES[event_type]]}):
        for who in final.members:
            found[who].add(final.year)
    for row in data.db.execute("SELECT DISTINCT wg_id, year FROM results JOIN competitions USING (competition_id) WHERE family = ? "
                               "AND level = 'senior' AND discipline IS NOT NULL", (event_type,)):
        found[str(row['wg_id'])].add(row['year'])
    return {who: years for who, years in found.items() if who.isdigit() and country in (None, data.names.countries.get(who))}


def oldest_competitor(data, event_type):
    """The highest age at a senior competition of this type, with a place or without."""
    found = [(max(years) - data.names.born[who], who) for who, years in editions(data, event_type).items() if who in data.names.born]
    most = max(age for age, _ in found)
    return most, {who: data.names.label(who) for age, who in found if age == most}


def most_editions(data, event_type, record, country=None):
    return reached({who: len(years) for who, years in editions(data, event_type, country).items()}, record, data)


def editions_in_a_row(data, event_type):
    careers = editions(data, event_type)
    held = sorted({year for years in careers.values() for year in years})
    best = {}
    for who, years in careers.items():
        runs = ''.join('1' if year in years else '0' for year in held).split('0')
        best[who] = max(map(len, runs))
    return longest(best, data)


def wins_in_a_row(data, where, places=(1,), at_least=None):
    """The longest run of one athlete in the competitions where they were, whatever the others did in between."""
    careers = defaultdict(list)
    for final in chosen(data, where):
        for who in final.members:
            careers[who, final.discipline].append(final.rank in places)
    best = defaultdict(int)
    for (who, _), done in careers.items():
        runs = ''.join('1' if one else '0' for one in done).split('0')
        best[who] = max(best[who], *map(len, runs))
    return longest(best, data, at_least)


def current_run(data, where, athlete, places):
    """The last finals of one athlete, back to the first one out of these places."""
    ranks = [final.rank for final in chosen(data, where, FINAL) if athlete in final.members]
    count = next((at for at, rank in enumerate(reversed(ranks)) if rank not in places), len(ranks))
    return count, {athlete: data.names.label(athlete)}
