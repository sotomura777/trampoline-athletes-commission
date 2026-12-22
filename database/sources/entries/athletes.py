"""Finds which athlete of the database each name of an entry list is.

The number on the lists is the licence, not the id of the athlete page (wg_id), so the join uses name, country and year of birth once,
here, and everything after it uses wg_id.
"""
import csv
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'data'
# Athletes of these federations have competed under a neutral code.
NEUTRAL = {'AIN', 'AIN1', 'AIN2'}
NEUTRAL_FROM = NEUTRAL | {'BLR', 'RUS'}
SAME_NAMES = Path(__file__).resolve().parents[2] / 'rules' / 'same_names.csv'


def key_of(name):
    """The same name whatever the accents, the capitals and the order."""
    plain = unicodedata.normalize('NFKD', name.upper()).encode('ascii', 'ignore').decode()
    return ' '.join(sorted(re.sub('[^A-Z ]', ' ', plain).split()))


def same_country(one, other):
    return one == other or (one in NEUTRAL_FROM and other in NEUTRAL_FROM and bool({one, other} & NEUTRAL))


class AthleteIndex:
    def __init__(self, athletes, years, settled=None):
        self.years = years
        self.settled = settled or {}
        self.by_name = defaultdict(list)
        for athlete in athletes:
            self.by_name[key_of(f"{athlete['lastname']} {athlete['firstname']}")].append(athlete)

    @classmethod
    def from_files(cls):
        with open(DATA / 'worldgymnastics_tra_athletes_profiles.csv', encoding='utf-8') as file:
            years = {row['wg_id']: row['year_of_birth'] for row in csv.DictReader(file)}
        with open(SAME_NAMES, encoding='utf-8') as file:
            settled = {(key_of(row['name']), row['country']): row['wg_id'] for row in csv.DictReader(file)}
        with open(DATA / 'worldgymnastics_tra_athletes_index.csv', encoding='utf-8') as file:
            return cls(list(csv.DictReader(file)), years, settled)

    def candidates(self, entry):
        settled = self.settled.get((key_of(f"{entry['lastname']} {entry['firstname']}"), entry['country']))
        if settled and not entry['year_of_birth']:
            return [{'wg_id': settled}]
        named = self.by_name.get(key_of(f"{entry['lastname']} {entry['firstname']}"), [])
        found = [athlete for athlete in named if same_country(athlete['country'], entry['country'])]
        if len(found) > 1:
            found = [athlete for athlete in found if self.agrees(athlete, entry)] or found
        return found

    def agrees(self, athlete, entry):
        year = self.years.get(athlete['wg_id'])
        gender = {'male': 'Men', 'female': 'Women'}.get(athlete['gender'])
        right_year = not year or not entry['year_of_birth'] or year == entry['year_of_birth']
        return right_year and entry['gender'] in (gender, 'Mixed')

    def add(self, athletes):
        known = {athlete['wg_id'] for same_name in self.by_name.values() for athlete in same_name}
        for athlete in athletes:
            if athlete['wg_id'] not in known:
                self.by_name[key_of(f"{athlete['lastname']} {athlete['firstname']}")].append(athlete)

    def identify(self, entries, search=None):
        """Fills wg_id in every entry. Returns the names that need a person to look at.

        search(country, last name) looks for athletes who are not in our files yet.
        """
        problems = []
        for entry in entries:
            found = self.candidates(entry)
            if not found and search:
                self.add(search(entry['country'][:3], entry['lastname']))
                found = self.candidates(entry)
            entry['wg_id'] = found[0]['wg_id'] if len(found) == 1 else ''
            if len(found) != 1:
                reason = 'is not in the database yet' if not found else f'could be {len(found)} athletes of the database'
                problems.append(f"{entry['lastname']} {entry['firstname']} ({entry['country']}): {reason}")
        return list(dict.fromkeys(problems))
