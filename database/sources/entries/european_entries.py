"""Reads the nominative list of the European Championships: one row per athlete and event, written in words."""
import re

import pdf_words

ROW = re.compile(r'^\s*(\d+)\s+([A-Z]{3}\d?)\s+(\S.*?) (JUN|SEN|U21) gymnast (\d+)\s+(\S.*)$')
GENDERS = {'Man': 'Men', "Men's": 'Men', 'Woman': 'Women', "Women's": 'Women', 'Mixed': 'Mixed'}


def event_of(category):
    if 'Synchronized' in category:
        discipline = 'SYN'
    elif category.startswith('Double Mini'):
        discipline = 'DMT'
    elif category.startswith('Tumbling'):
        discipline = 'TUM'
    else:
        discipline = 'TRA'
    return discipline, next((gender for word, gender in GENDERS.items() if word in category.split()), None)


def split_name(text):
    parts = re.split(r'\s{2,}', text.strip())
    if len(parts) == 2:
        return parts
    words = text.split()
    count = max(1, sum(1 for word in words[:-1] if word == word.upper()))
    return ' '.join(words[:count]), ' '.join(words[count:])


def read_nominative(pdf_path):
    """Senior entries only: the site does not keep lists of juniors."""
    entries, problems, numbers = [], [], []
    for line in pdf_words.text_of(pdf_path).splitlines():
        match = ROW.match(line)
        if not match:
            continue
        number, country, category, level, entry, name = match.groups()
        numbers.append(int(number))
        if level != 'SEN':
            continue
        discipline, gender = event_of(category)
        last, first = split_name(name)
        if not gender:
            problems.append(f'{last} {first} ({country}): unknown event "{category}"')
            continue
        entries.append({'country': country, 'lastname': last, 'firstname': first, 'year_of_birth': '',
                        'discipline': discipline, 'gender': gender, 'entry': entry})
    if not numbers:
        raise ValueError('no table of names in this file')
    gaps = sorted(set(range(1, max(numbers) + 1)) - set(numbers))
    return entries, problems + [f'row {number} of the official list was not read' for number in gaps]
