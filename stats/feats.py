"""The feats that are not scores: firsts, runs of titles, comebacks and curiosities, for the page /feats.

The facts are in database/sources/facts/. Which ones are shown, their drawings and their order: database/rules/feats.json.
"""
import csv
import re
from urllib.parse import urlparse

from stats import common

FACTS = common.ROOT / 'database/sources/facts/historical_facts.csv'
COVERAGE = 'World Championships since 1964, Olympic Games, Europeans, World Games and World Cups, in the four disciplines.'


def read_facts():
    with FACTS.open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def is_shown(row, rules):
    return row['status'] in rules['statuses'] and (rules['scope'] == 'world' or row['european'] != 'no')


def source_of(row):
    """The name to show and, when there is one, the address: 'gymnastics.sport, page 52'."""
    address = re.match(r'https?://\S+', row['source'])
    if not address:
        return {'name': row['source'][0].upper() + row['source'][1:]}
    page = re.search(r'\((page \d+)\)', row['source'])
    host = urlparse(address[0]).hostname.removeprefix('www.')
    return {'name': f'{host}, {page[1]}' if page else host, 'url': address[0]}


def describe(row, rules):
    group = next(group['name'] for group in rules['groups'] if row['topic'] in group['topics'])
    fact = {'id': row['id'], 'group': group, 'disciplines': row['discipline'].split('+'), 'gender': row['gender'], 'title': row['title_en'],
            'text': row['fact_en'], 'detail': row['detail_en'], 'source': source_of(row)}
    return fact | ({'estimated': True} if row['id'] in rules['estimates'] else {})


def collect(rules):
    facts = [describe(row, rules) for row in read_facts() if is_shown(row, rules)]
    shown = {fact['id'] for fact in facts}
    return {
        'coverage': COVERAGE, 'estimated': False, 'facts': facts, 'groups': [group['name'] for group in rules['groups']],
        'drawn': [drawing for drawing in rules['drawn'] if drawing['id'] in shown],
        'jumps': {discipline: [jump for jump in jumps if jump['id'] in shown] for discipline, jumps in rules['jumps'].items()},
    }


def build():
    return common.write_site_data('feats.json', collect(common.rule_json('feats.json')))
