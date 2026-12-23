"""Our vision: the story in front (/vision), one page for each theme (/vision/<theme>) and the same ideas in writing (/vision/in-writing).

A new theme is an entry of generator/vision/themes.json, its page in generator/vision/<slug>.html, its drawings in
site/assets/js/vision/<slug>.js and the drawing of its door in site/assets/js/vision.js.
The written page takes one section from generator/vision/writing/ for each line of its table, in the same order.
Nothing goes there before the owner approves it: the opinions are the owner's, who signs them. Called by split_site.py.
"""
import html
import json
import re
from pathlib import Path

import page_shell
import seo

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'generator/vision'
RULES = ROOT / 'database/rules/vision.json'
THEMES = json.loads((CONTENT / 'themes.json').read_text(encoding='utf-8'))
WRITING = {'address': 'vision/in-writing', 'title': 'Our vision, in writing',
           'description': 'What a trampoline athlete sees in the sport today, what should change and why, with the numbers behind it.'}
ADDRESSES = [f'vision/{theme["slug"]}' for theme in THEMES] + [WRITING['address']]


def read_data(name):
    return json.loads((ROOT / 'site/data' / name).read_text(encoding='utf-8'))


def fill(name, values):
    """Each {{name}} of the page takes its value; {{bed}} is left for page_shell."""
    page = (CONTENT / f'{name}.html').read_text(encoding='utf-8')
    for key, value in values.items():
        page = page.replace('{{' + key + '}}', str(value))
    return page


def words_of(theme):
    lines = [html.escape(line, quote=False) for line in theme['lines']]
    return {'slug': theme['slug'], 'theme': html.escape(theme['theme']), 'title': '<br>'.join(lines), 'link': f'/vision/{theme["slug"]}'}


def change_list(changes):
    return '\n'.join(f'<li><b>{one["year"]}</b><span>{html.escape(one["short"])}</span></li>' for one in changes)


def shared_numbers():
    """The numbers that a theme and the written page have in common."""
    data = read_data('vision.json')
    rules = json.loads(RULES.read_text(encoding='utf-8'))
    games, parks, changes = data['after_games'], data['parks'], data['rule_changes']
    return {f'games_{key}': value for key, value in games.items()} | {f'parks_{key}': value for key, value in parks.items()} | {
        'parks_latest_words': f'{parks["latest_parks"]:,}', 'share_parks': round(100 * parks['first_parks'] / parks['latest_parks'], 1),
        'share_back': round(100 * games['back'] / games['athletes'], 1), 'hours_on_trampoline': data['training']['hours_on_trampoline'],
        'change_years': len({one['year'] for one in changes}), 'rule_changes': html.escape(json.dumps(changes)),
        'triples': html.escape(json.dumps(data['triples'])), 'change_list': change_list(changes),
    } | selling(data, rules) | olympic(data, rules)


def olympic(data, rules):
    """Our place at the Games: athletes and events, with the address of each source."""
    games, missed, chosen = data['games'], data['finalists'], rules['olympic_games']
    following, artistic = chosen['next'], chosen['artistic']
    quotas = [{'name': 'Artistic', 'athletes': artistic['athletes']}, {'name': 'Trampoline', 'athletes': following['athletes']}]
    return {
        'games_list': html.escape(json.dumps(games)), 'games_first': games[0]['athletes'], 'games_places': games[-1]['athletes'],
        'quota_list': html.escape(json.dumps(quotas)), 'quota_artistic': artistic['athletes'],
        'events_artistic': artistic['events'], 'events_trampoline': following['events'],
        'share_first_games': round(100 * games[0]['athletes'] / games[-1]['athletes'], 1),
        'share_quota': round(100 * following['athletes'] / artistic['athletes'], 1),
        'finalists': missed['finalists'], 'finalists_absent': missed['absent'], 'finalists_worlds': missed['worlds_year'],
        'finalists_games': f'{missed["games_city"]} {missed["games_year"]}', 'brisbane_disciplines': chosen['after_next']['disciplines'],
        'source_quota_trampoline': following['source'], 'source_quota_artistic': artistic['source'],
        'source_brisbane': chosen['after_next']['source'], 'source_synchro': chosen['synchro']['source']}


def selling(data, rules):
    """Heroes, leagues and cities: the numbers of `stories` and `all-year`, with the address of each source."""
    weeks = data['weeks']
    return {f'series_{key}': value for key, value in data['series'].items()} | {
        f'league_{key}': value for key, value in data['club_league'].items()} | {
        'series_later': rules['series']['later']['major_reason'], 'source_series_later': rules['series']['later']['source'],
        'weeks_year': weeks['year'], 'weeks_all': weeks['weeks'], 'weeks_lit': len(weeks['with_competition']),
        'week_list': json.dumps(weeks['with_competition']), 'cities_words': rules['world_cup_cities']['words'],
        'circuit_from': rules['plans']['triathlon']['circuit_from'], 'source_circuit': rules['plans']['triathlon']['source'],
        'source_table_tennis': rules['plans']['table_tennis']['source'], 'source_series': rules['series']['source'],
        'source_league': rules['club_league']['source'],
        'source_cities': rules['world_cup_cities']['source'], 'source_agreement': rules['agreement']['source']}


def front_page(home):
    page = seo.PAGES['vision']
    content = fill('front', {'doors': '\n'.join(fill('door', words_of(theme)).strip() for theme in THEMES)})
    return page_shell.assemble(home, content, page_shell.head(page['title'], page['description'], '/vision', 'vision'), 'vision')


def theme_page(home, theme):
    head = page_shell.head(' '.join(theme['lines']).rstrip('.'), theme['description'], f'/vision/{theme["slug"]}', 'vision')
    return page_shell.assemble(home, fill(theme['slug'], words_of(theme) | shared_numbers()), head, f'vision/{theme["slug"]}')


def difficulty_in_words(chart):
    """The chart of the difficulty for who cannot see it: the first and the last value between two changes of the table."""
    years = chart['years']
    lines = []
    for gender in ('Men', 'Women'):
        marks = chart[gender]
        spans = [f'{marks[part[0]]} in {years[part[0]]} to {marks[part[-1]]} in {years[part[-1]]}' for part in chart['parts']]
        lines.append(f'{gender}: {"; ".join(spans)}.')
    changes = ' and in '.join(str(years[part[0]]) for part in chart['parts'][1:])
    return f'{" ".join(lines)} The table of difficulty changed in {changes}.'


def most_titles():
    """Everybody who shares the record of individual world titles, women first."""
    records = read_data('apparatus.json')['TRA']['records']
    record = next(one for one in records if one['name'] == 'Most world titles')
    return '\n'.join(f'<li><b>{html.escape(holder["name"])}</b><span>{record[gender]["value"]} titles</span></li>'
                     for gender in ('Women', 'Men') for holder in record[gender]['holders'])


def numbers():
    data = read_data('vision.json')
    first, latest, season = data['worlds']['first'], data['worlds']['latest'], data['season']
    charts = read_data('sport_numbers.json')['worlds']['disciplines']['TRA']['scores']
    return {f'first_{key}': value for key, value in first.items()} | {f'latest_{key}': value for key, value in latest.items()} | {
        f'share_{key}': round(100 * first[key] / latest[key], 1) for key in ('athletes', 'countries')} | {
        'season': season['year'], 'competitions': season['competitions'], 'competition_countries': season['countries'],
        'difficulty_in_words': difficulty_in_words(next(chart for chart in charts if chart['name'] == 'difficulty')),
        'most_titles': most_titles()}


def written_sections():
    """One for each line of the table at the top, in the same order."""
    names = re.findall(r'<a href="#(\w+)">', (CONTENT / 'in-writing.html').read_text(encoding='utf-8'))
    return ''.join((CONTENT / f'writing/{name}.html').read_text(encoding='utf-8') for name in names)


def written_page(home):
    head = page_shell.head(WRITING['title'], WRITING['description'], '/' + WRITING['address'], 'vision-writing')
    content = fill('in-writing', {'sections': written_sections()} | numbers() | shared_numbers())
    return page_shell.assemble(home, content, head, 'vision/difficulty')


def build(home):
    """Address -> finished page. home: the finished HTML of index.html."""
    pages = {'vision': front_page(home), WRITING['address']: written_page(home)}
    return pages | {f'vision/{theme["slug"]}': theme_page(home, theme) for theme in THEMES}
