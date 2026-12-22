"""The page /data as HTML: how much data there is, where it comes from, what is missing and how it was checked.

The numbers come from site/data/about_data.json (stats/about_data.py) and are written into the page when the site is built.
"""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[2] / 'site/data/about_data.json').read_text(encoding='utf-8'))
SMALLEST_BAR = 4
YEARS = f'{DATA["first_year"]} to {DATA["last_year"]}'
NOTE = 'the Commission still has to review the data read from the official books. If a number looks wrong, tell us.'


def number(value):
    return f'{value:,}'


NUMBERS = (
    ('athletes_with_results', 'athletes with results'), ('competitions', 'competitions'), ('routines', 'scored routines and passes'))

SOURCES = (
    ('Official', 'World Gymnastics results and profiles', f'Who the athletes are, their places and their total scores, {YEARS}.',
     'Personal stories are not copied: we keep name, country, year of birth and results.'),
    ('Official', 'Result books of the competitions', 'Every part of the score of each routine: execution, difficulty, time of flight, '
     'horizontal displacement and synchronisation. From World Gymnastics, European Gymnastics and the organisers.',
     f'{DATA["competitions_with_totals_only"]} competitions only have the total scores.'),
    ('Other', 'Older lists of results', f'{number(DATA["historic_places"])} places from championships, some from before the books were '
     'online: USA Gymnastics archives, Wikipedia and results websites.',
     f'{number(DATA["historic_places_confirmed"])} of them come from an official source or agree in two sources.'),
    ('Official', 'Codes of Points', 'The rules of each period, and when and why they changed.',
     'Shown year by year on the Rule changes page.'))

MISSING = (
    ('World Cups before 2002', 'Only the medals or the first places of most of them are known, and some have no published result.'),
    ('Some games and championships of the other continents', 'Asia and America are here since 2004, with gaps, and Africa '
     'only since 2018. Of some we only have the medals.'),
    ('Some of the oldest championships', 'They have the best places, not every athlete, and few have the parts of the score.'))

CHECKS = (
    ('Marks add up', f'In {number(DATA["routines_that_add_up"])} of {number(DATA["routines"])} routines, the parts of the score or the two '
     'routines add up to the total printed in the book. The others only print a total, or were read by eye.'),
    ('Two sources', 'Titles and medals of the best-known athletes were compared with a second, independent list.'),
    ('Every fix is written down', 'A correction has its date and its reason, and the whole database is built again.'))

RULES = (
    ('Major competitions only', 'Statistics and records use Olympic Games, World Championships, World Games, World Cups and continental '
     'championships and games. Smaller ones count for personal bests and national records, and the page says so.'),
    ('Every discipline apart', 'Trampoline, synchronised, double mini and tumbling are never mixed, and women and men are always apart.'),
    ('Seniors apart', 'Senior results are never mixed with juniors or age groups.'),
    ('Rules are not mixed', 'A record only compares marks made under rules that count that mark in the same way.'),
    ('Very easy routines are not records', 'Execution, time of flight and horizontal displacement need a minimum difficulty.'),
    ('Medals of every event', 'Individual, synchronised and team medals count. Individual trampoline, the Olympic event, is apart.'))


def heading(kick, title):
    return f'<div class="sh" style="margin-top:54px"><div><div class="kick">{kick}</div><h2 style="margin-top:8px">{title}</h2></div></div>'


def source(kind, title, text, limits):
    return (f'<article class="mxsrc"><div class="rlh"><span class="rlty">{kind}</span></div><h3>{title}</h3><p>{text}</p>'
            f'<p class="rlfx"><b>Good to know</b>{limits}</p></article>')


def bar(kind, most, spring):
    width = max(SMALLEST_BAR, round(kind['routines'] / most * 100))
    return (f'<div class="spo" style="--p:{width}%"><span class="sl">{kind["name"]} <small>{kind["from"]}–{kind["to"]}</small></span>'
            f'<span class="sline"><i class="spad"></i><span class="sp">{spring}</span><i class="knob"></i>'
            f'<em>{number(kind["routines"])}</em></span></div>')


def page(spring):
    most = max(kind['routines'] for kind in DATA['routines_by_kind'])
    numbers = ''.join(f'<div class="mxn"><b>{number(DATA[key])}</b><span>{words}</span></div>' for key, words in NUMBERS)
    bars = ''.join(bar(kind, most, spring) for kind in DATA['routines_by_kind'])
    missing = ''.join(f'<li><b>{title}.</b> {text}</li>' for title, text in MISSING)
    checks = ''.join(f'<div><b>{title}</b><p>{text}</p></div>' for title, text in CHECKS)
    rules = ''.join(f'<div class="mxrule"><i></i><div><b>{title}</b><p>{text}</p></div></div>' for title, text in RULES)
    return f'''<div class="mxnums">{numbers}</div>
{heading('Sources', 'Where it comes from')}<div class="mxsrcs">{''.join(source(*one) for one in SOURCES)}</div>
{heading('Detailed scores', 'Routines and passes by competition')}<div class="lead mxbars">{bars}</div>
{heading('Still missing', 'What we do not have')}<ul class="ab-missing">{missing}</ul>
{heading('Checks', 'How the numbers were checked')}<div class="mxchk">{checks}</div>
{heading('Rules we follow', 'How the data is read')}<div class="mxrules">{rules}</div>
<div class="mxnext" style="margin-top:54px"><div><small>Found a mistake?</small><b>Tell us and it gets fixed</b>
<p>Use the Fix or add data button, on any page.</p></div></div>'''
