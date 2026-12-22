"""The history, the records and the reference athletes of /tra, /dmt and /tum, as HTML.

Everything comes from site/data/apparatus.json (stats/apparatus.py) and is written into the page when the site is built.
"""
import json
from html import escape
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'site/data'
CONTENT = json.loads((DATA / 'apparatus.json').read_text(encoding='utf-8'))
PHOTOS = json.loads((DATA / 'photos.json').read_text(encoding='utf-8'))
ERAS = {'TRA': '/eras', 'DMT': '/eras-double-mini', 'TUM': '/eras-tumbling'}
GENDERS = ('Women', 'Men')
HOLDERS_SHOWN = 2
FIGURE = '''<svg class="sil" viewBox="0 0 200 240" aria-hidden="true"><circle cx="100" cy="78" r="42"/>
<path d="M18 240 C22 160 58 132 100 132 C142 132 178 160 182 240Z"/></svg>'''


def more(route, text):
    return f'<a class="more" href="#{route}">{text} →</a>'


def eras_link(discipline):
    return f'<p class="ap-eras"><a class="more" href="{ERAS[discipline]}">The full story, era by era →</a></p>'


def milestones(discipline):
    return ''.join(
        f'<button class="tn{" on" if index == 0 else ""}" data-i="{index}"><span class="ty">{escape(moment["year"])}</span>'
        f'<span class="td"></span><b>{escape(moment["title"])}</b><span class="tx">{escape(moment["text"])}</span></button>'
        for index, moment in enumerate(CONTENT[discipline]['milestones']))


def holder(person):
    name = escape(person['name'])
    if person['wg_id']:
        name = f'<a href="/athlete?id={person["wg_id"]}">{name}</a>'
    where = f'<small>{escape(person["event"])} {person["year"]}</small>' if 'event' in person else ''
    return f'<span class="ap-who">{name}, {person["country"]}{where}</span>'


def best(gender, mark):
    people = mark['holders']
    names = ''.join(map(holder, people[:HOLDERS_SHOWN]))
    others = len(people) - HOLDERS_SHOWN
    if others > 0:
        names += f'<span class="ap-who">and {others} more</span>'
    return f'<div class="ap-best"><span class="ap-gender">{gender}</span><b>{mark["value"]}</b>{names}</div>'


def rules_line(record):
    """'since 2025', or each gender apart when their rules changed in different years."""
    rules = [record[gender].get('rules') for gender in GENDERS]
    if not rules[0]:
        return f'Since {record["first"]}'
    if rules[0] == rules[1]:
        return f'Same rules {rules[0]}'
    return f'Same rules: women {rules[0]}, men {rules[1]}'


def records(discipline):
    cards = ''.join(
        f'<div class="rec"><span class="rl">{escape(record["name"])}</span><span class="rs">{rules_line(record)}</span>'
        f'{"".join(best(gender, record[gender]) for gender in GENDERS)}</div>' for record in CONTENT[discipline]['records'])
    note = 'Athletes of the whole world, any round of a major senior competition.'
    lowest = CONTENT['lowest_difficulty'][discipline]
    women, men = lowest['Women'], lowest['Men']
    below = f'{women}' if women == men else f'{women} for women and {men} for men'
    what = 'routines' if discipline == 'TRA' else 'passes'
    note += f' Much easier {what}, with a difficulty below {below}, are not records of execution.'
    return f'<div class="recs ap-records">{cards}</div><p class="ap-note">{note}</p>'


def credit(photo):
    credit_of = photo['credit']
    author, licence = escape(credit_of['author']), escape(credit_of.get('licence') or '')
    if credit_of.get('source'):
        author = f'<a href="{escape(credit_of["source"])}" rel="noopener">{author}</a>'
    if credit_of.get('licence_url'):
        licence = f'<a href="{escape(credit_of["licence_url"])}" rel="noopener">{licence}</a>'
    return f'{author}, {licence}' if licence else author


def athletes(discipline):
    cards, credits = [], []
    for athlete in CONTENT[discipline]['athletes']:
        photo = PHOTOS.get(str(athlete['wg_id']), {}).get('portrait')
        picture = FIGURE
        if photo:
            picture = f'<img src="{photo["src"]}" width="{photo["width"]}" height="{photo["height"]}" alt="" loading="lazy">'
            credits.append(f'{escape(athlete["name"])} by {credit(photo)}')
        cards.append(f'<a class="ref ap-ref" href="/athlete?id={athlete["wg_id"]}"><div class="rph">{picture}</div>'
                     f'<b>{escape(athlete["name"])}</b><span>{athlete["country"]} · {athlete["from"]}–{athlete["to"]}</span></a>')
    photos = f'<p class="ap-note">Photos, edited: {"; ".join(credits)}.</p>' if credits else ''
    return f'<div class="refs">{"".join(cards)}</div>{photos}'
