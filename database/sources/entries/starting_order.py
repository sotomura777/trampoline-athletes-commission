"""Reads the starting order of a World Cup: who jumps in which qualification group and in what place.

World Championships and Europeans draw countries instead of athletes and use another layout, not read yet.
"""
import re

import pdf_words
from athletes import key_of
from registration_tables import split_name

GROUP = re.compile(r'^\s*(IND|SYN|TUM|DMT)\s+(M|W|Mx|Men|Women|Mxd|Mixed)\s*[-–]\s*Group\s*(\d+)\s*$', re.I)
ATHLETE = re.compile(r'^\s*(?:(\d{1,2})\s+)?(?:([A-Z]{3}\d?)\s+)?(\d{3,6})\s+([^\W\d].*?)(?:\s+([A-Z]{3} ?[12]?))?\s*$')
DISCIPLINES = {'IND': 'TRA', 'SYN': 'SYN', 'TUM': 'TUM', 'DMT': 'DMT'}
GENDERS = {'m': 'Men', 'w': 'Women', 'mx': 'Mixed', 'men': 'Men', 'women': 'Women', 'mxd': 'Mixed', 'mixed': 'Mixed'}


def rows_of(text):
    """One row per athlete. The second athlete of a pair has no number or country of its own: they are the ones above."""
    rows, event, place, country = [], None, None, ''
    for line in text.splitlines():
        group = GROUP.match(line)
        if group:
            event = (DISCIPLINES[group[1].upper()], GENDERS[group[2].lower()], int(group[3]))
            place = None
            continue
        athlete = ATHLETE.match(line)
        if event and athlete:
            number_in_group, country_before, licence, name, country_after = athlete.groups()
            place = int(number_in_group) if number_in_group else place
            country = (country_before or country_after or country).replace(' ', '')
            discipline, gender, number = event
            rows.append({'discipline': discipline, 'gender': gender, 'group': number, 'start': place,
                         'country': country,
                         'licence': licence, 'name': ' '.join(name.split())})
    return rows


def add_groups(entries, rows):
    """Writes group and starting place in the entries. Returns what does not agree between the two lists."""
    by_licence = {(row['discipline'], row['gender'], row['licence']): row for row in rows}
    problems = []
    for entry in entries:
        row = by_licence.pop((entry['discipline'], entry['gender'], entry['licence']), None) or by_name(by_licence, entry)
        if row:
            entry.update(group=row['group'], start=row['start'])
        else:
            who = f"{entry['lastname']} {entry['firstname']} ({entry['country']}), {entry['discipline']} {entry['gender']}"
            problems.append(f'{who}: entered, but not in the starting order')
    for row in by_licence.values():
        problems.append(f"{row['name']}, {row['discipline']} {row['gender']}: in the starting order, but not entered")
    return problems


def by_name(rows, entry):
    name = key_of(f"{entry['lastname']} {entry['firstname']}")
    for key, row in rows.items():
        if key[:2] == (entry['discipline'], entry['gender']) and name == key_of(row['name']):
            return rows.pop(key)
    return None


def as_entries(rows, nominative):
    """The entries as the starting order has them, for when it is newer than the nominative list."""
    known = {entry['licence']: entry for entry in nominative}
    entries = []
    for row in rows:
        person = known.get(row['licence'])
        last, first = (person['lastname'], person['firstname']) if person else split_name(row['name'].split())
        entries.append({'country': row['country'], 'licence': row['licence'], 'lastname': last, 'firstname': first,
                        'year_of_birth': person['year_of_birth'] if person else '', 'discipline': row['discipline'],
                        'gender': row['gender'], 'entry': f"{row['group']}-{row['start']}", 'group': row['group'], 'start': row['start']})
    return entries
