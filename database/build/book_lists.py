"""The places of one event of a result book, worked out from its exercises. No database here: rows in, places out."""
from collections import defaultdict, namedtuple

Entry = namedtuple('Entry', 'name wg_id country place score exercises')
SMALLEST_TEAM = 2   # one athlete per country in each discipline is the all-around team event, not a team of that discipline


def number(text):
    return int(text) if str(text).isdigit() else None


def places_of(rows, counted=sum):
    """One Entry per athlete or pair of one phase. The printed place counts.
    It is worked out from the total only where the book has none. `counted`: sum adds the exercises, max keeps the best one."""
    marks = defaultdict(list)
    for row in rows:
        marks[row.athlete].append(row)
    totals = {name: round(done[0].printed_total if done[0].printed_total == done[0].printed_total else
                          counted([row.score for row in done if row.score == row.score] or [0]), 3) for name, done in marks.items()}
    ordered = sorted(totals.values(), reverse=True)
    by_total = {name: ordered.index(total) + 1 for name, total in totals.items()}
    printed = {name: number(done[0].rank) for name, done in marks.items()}
    agrees = all(place in (None, by_total[name]) for name, place in printed.items())
    entries = []
    for name, done in marks.items():
        place = printed[name]
        if place is None and agrees and done[0].rank == '':
            place = by_total[name]
        entries.append(Entry(name, done[0].wg_id, done[0].country, place, totals[name], len(done)))
    return entries


def final_places(phases):
    """Final 2 decides the first four places and Final 1 the others. The oldest books have one list: finalists did more exercises."""
    if 'final 2' in phases:
        first = places_of(phases['final 2'])
        names = {entry.name for entry in first}
        others = places_of(phases.get('final 1', []))
        return first + [entry for entry in others if entry.name not in names and entry.place and entry.place > len(first)]
    for phase in ('final', 'final 1'):
        if phase in phases:
            return places_of(phases[phase])
    everybody = places_of(phases.get('all exercises', []))
    most = max((entry.exercises for entry in everybody), default=0)
    return [entry for entry in everybody if entry.exercises == most]


def team_places(rows):
    """(wg_id, country, place) of each member, when the place printed beside the members is the one of the team."""
    printed, members = defaultdict(set), defaultdict(dict)
    for row in rows:
        members[row.country][row.athlete] = row
        if number(row.rank):
            printed[row.country].add(number(row.rank))
    places = {country: next(iter(found)) for country, found in printed.items() if len(found) == 1}
    athletes = sum(len(members[country]) for country in places)
    if not places or len(places) < len(printed) or min(places.values()) != 1 or athletes < SMALLEST_TEAM * len(places):
        return []
    return [(row.wg_id, row.country, place) for country, place in places.items() for row in members[country].values()]
