"""The official number of athletes whose name in a result book was not tied to a profile.

Some books print no country (the South American Championships of 2026) and some athletes have changed country since (Kateryna Kuleshova
jumped for Ukraine in 2022). The number is filled in only when nobody else can be meant: one single athlete of that name and gender who
is from the printed country, or the book prints no country, or the number is in a pair of the same competition.
"""
from collections import defaultdict

from sources.entries.athletes import key_of

FIRST_YEAR = 2009   # before it, few athletes have a profile and one with the same name proves nothing
GENDERS = {'male': 'Men', 'female': 'Women'}


def numbers_in_pairs(exercises):
    """{(competition, name): number} of the members of the pairs."""
    pairs = exercises[exercises.wg_id.str.contains('|', regex=False)].drop_duplicates(['event_id', 'athlete', 'wg_id'])
    found = {}
    for pair in pairs.itertuples():
        names, numbers = pair.athlete.split(' / '), pair.wg_id.split('|')
        if len(names) == len(numbers):
            found.update({(pair.event_id, key_of(name)): number for name, number in zip(names, numbers) if number})
    return found


def fill_missing_numbers(exercises, athletes):
    profiles = defaultdict(list)
    for athlete in athletes.itertuples():
        profiles[key_of(f'{athlete.lastname} {athlete.firstname}'), GENDERS.get(athlete.gender)].append(athlete)
    in_pairs = numbers_in_pairs(exercises)
    unknown = exercises[(exercises.wg_id == '') & (exercises.year >= FIRST_YEAR) & (exercises.level == 'senior')
                        & (exercises.discipline != 'SYN')]
    for index, row in zip(unknown.index, unknown.itertuples()):
        named = profiles.get((key_of(row.athlete), row.gender), [])
        if len(named) != 1:
            continue
        number = str(named[0].wg_id)
        if row.country in ('', named[0].country_code) or in_pairs.get((row.event_id, key_of(row.athlete))) == number:
            exercises.loc[index, ['wg_id', 'country']] = number, row.country or named[0].country_code
    return exercises
