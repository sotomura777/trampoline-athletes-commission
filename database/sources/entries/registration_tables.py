"""Reads the registration tables that World Gymnastics publishes for World Cups and World Championships.

Nominative registrations have one row per athlete, definitive registrations one row per country. The columns change from one
competition to the next, so each number is placed by the heading above it and never by its order.
"""
import re
from collections import Counter

import pdf_words

COUNTRY = re.compile(r'[A-Z]{3}\d?')
YEAR = re.compile(r'(?:19|20)\d\d')
LICENCE = re.compile(r'\d{3,6}')
MARK = re.compile(r'\d{1,2}|R\d?')
HEADING_REACH = 7   # points: words of one heading
MARK_REACH = 11     # points: a number and the centre of its heading
GENDERS = {'MEN': 'Men', 'M': 'Men', 'WOM': 'Women', 'W': 'Women', 'MXD': 'Mixed', 'MX': 'Mixed'}
DISCIPLINES = {'SYN': 'SYN', 'TUM': 'TUM', 'DMT': 'DMT', 'IND': 'TRA'}
OTHER_COLUMNS = {'TOTAL', 'COACHES', 'JUDGES', 'STAFF', 'PARAMEDICAL', 'MANAGERS', 'DOCTORS'}


def headings_of(words, first_row):
    """Centre of each column of athletes -> (discipline, gender)."""
    above = [word for word in words if word.y < first_row]
    found = []
    for word in above:
        gender = GENDERS.get(word.text.upper())
        if not gender:
            continue
        near = {other.text.upper() for other in above if abs(other.x - word.x) < HEADING_REACH}
        discipline = next((DISCIPLINES[key] for key in DISCIPLINES if key in near), None)
        if discipline and not near & OTHER_COLUMNS:
            found.append((word.x, (discipline, gender)))
    return found


def place(marks, headings, label):
    """Puts each number under its heading. Returns the columns and the problems found."""
    columns, problems = {}, []
    for mark in marks:
        distance, column = min((abs(x - mark.x), name) for x, name in headings)
        if distance > MARK_REACH:
            problems.append(f'{label}: the number {mark.text} is under no heading')
        else:
            columns[column] = mark.text
    return columns, problems


def split_row(row):
    """(row number, country, the words after the country) or None if this is not a row of the table."""
    if len(row) > 1 and row[0].text.isdigit() and COUNTRY.fullmatch(row[1].text):
        number, country, rest = int(row[0].text), row[1].text, row[2:]
        if country == 'AIN' and rest and rest[0].text in ('1', '2') and rest[0].x - row[1].x < 25:
            return number, country + rest[0].text, rest[1:]
        return number, country, rest
    return None


def split_name(words):
    """Last names are in capitals and come first."""
    count = 0
    while count < len(words) - 1 and words[count] == words[count].upper():
        count += 1
    count = max(count, 1)
    return ' '.join(words[:count]), ' '.join(words[count:])


def rows_of(pages):
    for page_words in pages:
        for word in sorted(page_words, key=lambda item: item.y):
            if COUNTRY.fullmatch(word.text):
                row = pdf_words.row_at(page_words, word.y)
                parts = split_row(row)
                if parts and row[1] == word:
                    yield word.y, parts


def table_of(pdf_path):
    """Headings of the table and its rows: (row number, country, words)."""
    pages = pdf_words.pages_of(pdf_path)
    rows = list(rows_of(pages))
    if not rows:
        raise ValueError('no table of countries in this file')
    headings = headings_of(pages[0], rows[0][0])
    if not headings:
        raise ValueError('no headings of disciplines in this file')
    return headings, [parts for _, parts in rows]


def missing_rows(rows):
    """The rows are numbered, so a row that was not read leaves a gap."""
    numbers = Counter(number for number, _, _ in rows)
    gaps = [number for number in range(1, max(numbers) + 1) if numbers[number] != 1]
    if gaps and len(rows) == max(numbers):
        return []   # as many rows as the last number says: the official list has a typing mistake in the numbers
    return [f'row {number} of the official list was not read or appears twice' for number in gaps]


def athlete_of(words):
    """(licence, last name, first name, year of birth, marks, swapped) of one row of names."""
    year_at = next((i for i, word in enumerate(words) if i > 1 and YEAR.fullmatch(word.text)), None)
    if year_at and LICENCE.fullmatch(words[0].text):
        name, year = words[1:year_at], words[year_at].text
        return (words[0].text, *split_name([word.text for word in name]), year, words[year_at + 1:], False)
    licence_at = next((i for i, word in enumerate(words) if i > 1 and LICENCE.fullmatch(word.text)), None)
    if licence_at and YEAR.fullmatch(words[0].text):
        name = words[1:licence_at]
        licence, year = words[licence_at].text, words[0].text
        return (licence, *split_name([word.text for word in name]), year, words[licence_at + 1:], True)
    return None


def read_nominative(pdf_path):
    """One entry per athlete and event, and the list of what needs a person to look at."""
    headings, rows = table_of(pdf_path)
    entries, problems = [], missing_rows(rows)
    for number, country, words in rows:
        athlete = athlete_of(words)
        if not athlete:
            problems.append(f'row {number} ({country}) could not be read')
            continue
        licence, last, first, year, rest, swapped = athlete
        if swapped:
            problems.append(f'{last} {first} ({country}): year and licence are swapped in the official list')
        marks = [word for word in rest if MARK.fullmatch(word.text)]
        columns, misplaced = place(marks, headings, f'{last} {first} ({country})')
        problems += misplaced
        if not columns:
            problems.append(f'{last} {first} ({country}): is on the list but in no event')
        for (discipline, gender), entry in columns.items():
            entries.append({'country': country, 'licence': licence, 'lastname': last, 'firstname': first, 'year_of_birth': year,
                            'discipline': discipline, 'gender': gender, 'entry': entry})
    return entries, problems


def read_definitive(pdf_path):
    """How many athletes, or pairs in synchronised, each country enters in each event."""
    headings, rows = table_of(pdf_path)
    counts, problems = [], missing_rows(rows)
    for _, country, words in rows:
        numbers = [word for word in words if word.text.isdigit()]
        for x, (discipline, gender) in headings:
            near = [word for word in numbers if abs(word.x - x) < MARK_REACH]
            if len(near) != 1:
                problems.append(f'{country}: no clear number for {discipline} {gender}')
            elif near[0].text != '0':
                counts.append({'country': country, 'discipline': discipline, 'gender': gender, 'entries': int(near[0].text)})
    return counts, problems
