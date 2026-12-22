"""Reads the decisions of the commission, kept as data in database/rules/."""
import csv
import json
from pathlib import Path

RULES = Path(__file__).resolve().parent / 'rules'


def rule_rows(name):
    with open(RULES / name, encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def rule_json(name):
    return json.loads((RULES / name).read_text(encoding='utf-8'))


def european_federations():
    return {row['country_code'] for row in rule_rows('european_federations.csv')}


def world_cup_points():
    """{place: points} of the World Cup series, the same table for every discipline."""
    return dict(enumerate(rule_json('world_cup.json')['points_by_place'], start=1))
