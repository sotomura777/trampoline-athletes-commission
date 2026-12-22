"""In which period of the rules a mark belongs.

Decided by the owner on 22/12/2026: each record is divided only by the code changes that affect that record.
The periods are in database/rules/record_periods.csv.
"""
try:
    from read_rules import rule_rows
except ModuleNotFoundError:      # used as part of the package, by stats/
    from database.read_rules import rule_rows

VOLUNTARY = 'voluntary'
COMPULSORY = 'compulsory'      # the first qualification routine of trampoline, until 2021


def load_periods():
    """{(discipline, gender, mark, routine): [(first year, last year or None, name)]}. The name of an open period ends in '-'."""
    periods = {}
    for row in rule_rows('record_periods.csv'):
        genders = ('Women', 'Men') if row['gender'] == 'both' else (row['gender'],)
        last = int(row['to_year']) if row['to_year'] else None
        for gender in genders:
            key = row['discipline'], gender, row['mark'], row['routine']
            periods.setdefault(key, []).append((int(row['from_year']), last, f"{row['from_year']}-{row['to_year']}"))
    return periods


def compulsory_names():
    """{'2011-2016': '2 difficulty elements', ...}: what the compulsory routine asked for in each period."""
    return {f"{row['from_year']}-{row['to_year']}": row['what_changes']
            for row in rule_rows('record_periods.csv') if row['routine'] == COMPULSORY}


PERIODS = load_periods()


def period_of(discipline, gender, mark, year, compulsory=False):
    """'2017-2024', '2025-' while the rule is still in use, or None when that mark did not count that year."""
    for first, last, name in PERIODS.get((discipline, gender, mark, COMPULSORY if compulsory else VOLUNTARY), []):
        if first <= year and (last is None or year <= last):
            return name
    return None


def in_words(name):
    """'2017–2024' or 'since 2025'."""
    first, _, last = name.partition('-')
    return f'{first}–{last}' if last else f'since {first}'
