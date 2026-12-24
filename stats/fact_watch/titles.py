"""Titles and medals: who has most, who won them in a row, in the same year or on the same day.

Every measure gives (value, {who: words}). `where` says which finals count: {"family": [...], "discipline": [...], "gender": [...],
"kind": [...], "country": [...], "years": [from, to]}, each part only when it matters.
"""
from collections import defaultdict

from stats.fact_watch.finals import EUROPEANS, OLYMPICS, WORLDS

ALL_MEDALS = (1, 2, 3)


def fits(final, where):
    first, last = where.get('years', (0, 9999))
    named = all(getattr(final, part) in wanted for part, wanted in where.items() if part != 'years')
    return named and first <= final.year <= last


def chosen(data, where, places=None):
    return [final for final in data.finals if fits(final, where) and (places is None or final.rank in places)]


def owners(final, by):
    """Whose the place is: each member, the pair or the country."""
    if by == 'member':
        return final.members
    return ('|'.join(sorted(final.members)),) if by == 'pair' else (final.country,)


def longest(counts, data, at_least=None):
    """The highest count and who has it, or everybody from a count on, each with the count."""
    most = max(counts.values(), default=0)
    if at_least is None:
        return most, {who: data.names.label(who) for who, count in counts.items() if count == most and most}
    return most, {who: f'{data.names.label(who)} {count}' for who, count in counts.items() if count >= at_least}


def reached(counts, record, data):
    """For a record that our tables do not have whole: only who gets to it is counted."""
    count, who = longest({who: count for who, count in counts.items() if count >= record}, data)
    return max(count, record), who


def most(data, where, places=(1,), by='member', at_least=None):
    counts = defaultdict(int)
    for final in chosen(data, where, places):
        for who in owners(final, by):
            counts[who] += 1
    return longest(counts, data, at_least)


def total(data, where, places=(1,)):
    """How many medals, and how many of each colour."""
    finals = chosen(data, where, places)
    return len(finals), {f'place {place}': str(sum(final.rank == place for final in finals)) for place in places}


def in_a_row(data, where, places=(1,), by='member', at_least=None, without_title=False):
    """The longest run of editions of the same event."""
    events = defaultdict(lambda: defaultdict(set))
    for final in chosen(data, where):
        events[final.family, final.discipline, final.gender, final.kind][final.year, final.start].add(final)
    best, winners = defaultdict(int), set()
    for editions in events.values():
        running = {}
        for _, finals in sorted(editions.items(), key=lambda edition: edition[0]):
            placed = {who for final in finals if final.rank in places for who in owners(final, by)}
            winners |= {who for final in finals if final.rank == 1 for who in owners(final, by)}
            running = {who: running.get(who, 0) + 1 for who in placed}
            for who, count in running.items():
                best[who] = max(best[who], count)
    kept = {who: count for who, count in best.items() if not (without_title and who in winners)}
    return longest(kept, data, at_least)


def same_year(data, families, where, by='member'):
    """Who won the same event in every one of these competitions of one year."""
    won = defaultdict(set)
    for final in chosen(data, where, (1,)):
        for who in owners(final, by):
            won[who, final.year, final.discipline, final.gender].add(final.family)
    found = defaultdict(list)
    for (who, year, *_), wins in won.items():
        if wins >= set(families):
            found[who].append(year)
    return len(found), {who: f'{data.names.label(who)} {", ".join(map(str, sorted(years)))}' for who, years in found.items()}


def held_together(data, where):
    """Who had the Olympic, the world and the European title at the same time."""
    champion, found = {}, {}
    for final in chosen(data, where | {'family': [OLYMPICS, WORLDS, EUROPEANS]}, (1,)):
        champion[final.gender, final.family] = final.members
        holders = [champion.get((final.gender, family)) for family in (OLYMPICS, WORLDS, EUROPEANS)]
        if holders[0] and holders.count(holders[0]) == 3:
            found.setdefault(holders[0][0], data.names.label(holders[0][0]))
    return len(found), found


def in_one_competition(data, where, at_least):
    """Who won this many gold medals in one competition."""
    won = defaultdict(int)
    for final in chosen(data, where, (1,)):
        for who in final.members:
            won[who, final.family, final.year if final.family == WORLDS else final.start] += 1
    found = defaultdict(int)
    for (who, *_), count in won.items():
        found[who] += count >= at_least
    winners = {who: times for who, times in found.items() if times}
    return max(won.values()), {who: f'{data.names.label(who)} {times}' for who, times in winners.items()}


def on_several_apparatus(data, where, places=(1,), same_competition=False):
    """Who has individual places on two apparatus, in a career or in one competition."""
    won = defaultdict(set)
    for final in chosen(data, where, places):
        won[final.members[0], final.year if same_competition else None].add(final.discipline)
    found = {who for (who, _), disciplines in won.items() if len(disciplines) > 1}
    return len(found), {who: data.names.label(who) for who in found}


def every_colour(data, where):
    colours = defaultdict(set)
    for final in chosen(data, where, ALL_MEDALS):
        for who in final.members:
            colours[who].add(final.rank)
    found = [who for who, ranks in colours.items() if len(ranks) == len(ALL_MEDALS)]
    return len(found), {who: data.names.label(who) for who in found}


def never_world_champion(data, where):
    """The Olympic champions without the individual world title."""
    world = {final.members[0] for final in chosen(data, where | {'family': [WORLDS]}, (1,))}
    found = {final.members[0] for final in chosen(data, where | {'family': [OLYMPICS]}, (1,))} - world
    return len(found), {who: data.names.label(who) for who in found}


def reigning_champion_wins(data, where):
    """The number of Olympic finals, and the world champions who then won the next Games."""
    champion, found, games = {}, {}, 0
    for final in chosen(data, where | {'family': [OLYMPICS, WORLDS]}, (1,)):
        if final.family == WORLDS:
            champion[final.gender] = final.members
            continue
        games += 1
        if champion.get(final.gender) == final.members:
            found[final.members[0]] = data.names.label(final.members[0])
    return games, found
