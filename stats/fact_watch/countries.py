"""The facts about countries: whole podiums, first medals and the size of the World Championships."""
from collections import defaultdict

from stats.fact_watch.titles import ALL_MEDALS, chosen

SAME_COUNTRY = {'FRG': 'GER'}   # West Germany counts as Germany, as the page says


def medals_of_countries(data, where, places=ALL_MEDALS):
    """How many countries have one."""
    found = {SAME_COUNTRY.get(final.country, final.country) for final in chosen(data, where, places)}
    return len(found), {country: country for country in found}


def whole_podium(data, where, places=ALL_MEDALS):
    """The finals where one country had every one of these places: the three medals, or the first two."""
    podiums = defaultdict(lambda: defaultdict(set))
    for final in chosen(data, where, places):
        podiums[final.year, final.discipline, final.gender][final.country].add(final.members)
    found = {f'{year} {discipline} {gender}': country for (year, discipline, gender), countries in podiums.items()
             for country, entries in countries.items() if len(entries) == len(places) and len(countries) == 1}
    return len(found), found


def first_medal_was_gold(data, where):
    """The countries whose only medal, in the first Worlds where they had one, was a title."""
    first = {}
    for final in chosen(data, where, ALL_MEDALS):
        country = SAME_COUNTRY.get(final.country, final.country)
        year, ranks = first.setdefault(country, (final.year, []))
        if year == final.year:
            ranks.append(final.rank)
    began = min(year for year, _ in first.values())
    found = {country: str(year) for country, (year, ranks) in first.items() if ranks == [1] and year > began}
    return len(found), found


def biggest(data, where):
    """The Worlds with most athletes in the individual events."""
    athletes = defaultdict(set)
    for final in chosen(data, where):
        athletes[final.year].add(final.members[0])
    year = max(athletes, key=lambda one: len(athletes[one]))
    return len(athletes[year]), {str(year): str(year)}
