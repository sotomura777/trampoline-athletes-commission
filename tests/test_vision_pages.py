"""Our vision: every theme has its page, its door and its drawings; the numbers of the written page come from the data."""
import csv
import json
import re
from pathlib import Path

import seo
import vision_pages

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
PAGES = {address: (SITE / f'{address}.html').read_text(encoding='utf-8') for address in ('vision', *vision_pages.ADDRESSES)}
WRITING = PAGES['vision/in-writing']
NUMBERS = json.loads((SITE / 'data/vision.json').read_text(encoding='utf-8'))


def test_every_theme_has_a_door_a_page_and_its_drawings():
    scenes = (SITE / 'assets/js/vision.js').read_text(encoding='utf-8')
    for theme in vision_pages.THEMES:
        assert PAGES['vision'].count(f'href="/vision/{theme["slug"]}"') == 1
        assert f"'door-{theme['slug']}'" in scenes
        assert (SITE / f'assets/js/vision/{theme["slug"]}.js').exists()


def test_nothing_is_left_to_fill_in():
    assert all('{{' not in page for page in PAGES.values())


def test_the_links_lead_to_pages_that_exist():
    for template in vision_pages.CONTENT.glob('*.html'):
        links = re.findall(r'href="/([^"{]*)"', template.read_text(encoding='utf-8'))
        assert all(link in seo.PAGES or link in vision_pages.ADDRESSES for link in links), template.name


def test_the_roadmap_and_the_proposals_left_the_site():
    home = (SITE / 'index.html').read_text(encoding='utf-8')
    redirects = (SITE / '_redirects').read_text(encoding='utf-8')
    for route in ('roadmap', 'proposals'):
        assert route not in seo.PAGES
        assert f'href="/{route}"' not in home
        assert f'/{route} /vision 301\n' in redirects
    assert 'href="/submit"' in home


def test_the_pages_are_in_the_sitemap():
    sitemap = (SITE / 'sitemap.xml').read_text(encoding='utf-8')
    assert all(f'/{address}</loc>' in sitemap for address in PAGES)


def test_the_first_worlds_are_the_ones_of_the_timeline():
    first = json.loads((ROOT / 'database/rules/vision.json').read_text(encoding='utf-8'))['first_worlds']
    with (ROOT / first['source']).open(encoding='utf-8', newline='') as file:
        told = ' '.join(' '.join(map(str, row)) for row in csv.reader(file) if row[0] == first['timeline_date'])
    assert f"{first['athletes']} athletes of {first['countries']} countries" in told


def test_the_latest_worlds_are_the_ones_of_the_charts_of_the_sport():
    charts = json.loads((SITE / 'data/sport_numbers.json').read_text(encoding='utf-8'))['worlds']['disciplines']['TRA']['evolution']
    athletes = next(chart for chart in charts if chart['name'] == 'athletes')
    latest = NUMBERS['worlds']['latest']
    assert (latest['year'], latest['athletes']) == (athletes['years'][-1], athletes['Women'][-1] + athletes['Men'][-1])
    assert f'>{latest["athletes"]}</i>' in WRITING


def test_the_season_counts_only_major_senior_competitions():
    calendar = json.loads((SITE / 'data/calendar.json').read_text(encoding='utf-8'))
    season = next(one for one in calendar['seasons'] if one['year'] == NUMBERS['season']['year'])
    seniors = next(group for group in season['groups'] if group['name'] == 'Seniors')['competitions']
    assert NUMBERS['season']['competitions'] == sum(not one['smaller'] for one in seniors)
    assert all(one['start'][:4] > str(season['year']) for one in calendar['to_come'])


def test_who_came_back_after_paris():
    """Checked by hand on 23 December 2026: 32 athletes, two without a result since then, 27 at the Worlds of Pamplona."""
    games = NUMBERS['after_games']
    assert (games['city'], games['athletes'], games['worlds_city'], games['at_worlds']) == ('Paris', 32, 'Pamplona', 27)
    assert 30 <= games['back'] <= games['athletes']
    assert f'{games["back"]} of {games["athletes"]} have competed again' in PAGES['vision/for-life']


def test_the_champions_of_paris_came_back_when_the_page_says(db):
    """Litvinovich in the first World Cup of the cycle; Page in the second, not in the first."""
    cups = db.execute("""SELECT event_id FROM exercises WHERE event_type = 'World Cup' AND level = 'senior' AND discipline = 'TRA'
        AND date > '2024-08-11' GROUP BY event_id ORDER BY MIN(date) LIMIT 2""").fetchall()
    first, second = ({row[0] for row in db.execute('SELECT wg_id FROM exercises WHERE event_id = ?', (cup[0],))} for cup in cups)
    litvinovich, page = '67041', '30152'
    assert litvinovich in {str(one) for one in first}
    assert page in {str(one) for one in second} - {str(one) for one in first}


def test_numbers_from_outside_have_their_source_on_the_page():
    rules = json.loads((ROOT / 'database/rules/vision.json').read_text(encoding='utf-8'))
    assert rules['trampoline_parks']['source'] in PAGES['vision/everyone'] and rules['trampoline_parks']['source'] in WRITING
    assert rules['training']['source'] in PAGES['vision/for-life']
    assert rules['agreement']['source'] in WRITING
    selling = {'stories': rules['series'], 'all-year': rules['club_league'], 'plan': rules['plans']['triathlon']}
    for theme, number in selling.items():
        assert number['source'] in PAGES[f'vision/{theme}'] and number['source'] in WRITING
    for part in ('next', 'artistic', 'after_next'):
        assert rules['olympic_games'][part]['source'] in PAGES['vision/olympics'] and rules['olympic_games'][part]['source'] in WRITING


def test_the_changes_of_the_rules_are_in_the_timeline():
    chosen = json.loads((ROOT / 'database/rules/vision.json').read_text(encoding='utf-8'))['rule_changes']
    with (ROOT / chosen['source']).open(encoding='utf-8', newline='') as file:
        told = {(row['date'], row['topic']) for row in csv.DictReader(file) if 'TRA' in row['discipline'].split(';')}
    assert all((one['date'], one['topic']) in told for one in chosen['changes'])
    years = {one['year'] for one in NUMBERS['rule_changes']}
    assert len(years) == len(NUMBERS['rule_changes']) and f'{len(years)} years with changes' in WRITING


def test_the_triples_are_the_ones_of_the_facts():
    words = {1: 'One', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 10: 'ten'}
    chosen = json.loads((ROOT / 'database/rules/vision.json').read_text(encoding='utf-8'))['triples']
    with (ROOT / chosen['source']).open(encoding='utf-8', newline='') as file:
        told = next(' '.join(row) for row in csv.reader(file) if row[0] == chosen['fact'])
    for year, count in chosen['steps']:
        assert words[count] in told and str(year) in told
    assert [one['triples'] for one in NUMBERS['triples']] == [count for _, count in chosen['steps']]


def test_the_places_at_the_games_have_not_grown_since_athens():
    """Checked on 23 December 2026: 24 athletes in Sydney, 32 since Athens and 32 places in the official system of Los Angeles."""
    games = [one['athletes'] for one in NUMBERS['games']]
    assert (NUMBERS['games'][0]['year'], games[0], set(games[1:])) == (2000, 24, {32})
    assert '32 places. Still 32.' in PAGES['vision/olympics']


def test_the_finalists_who_were_not_in_paris(db):
    """Birmingham 2023, individual: Alice Gomes, Pedro Ferreira and Ryosuke Sakai were in a final and not at the Games."""
    finals = db.execute("""SELECT DISTINCT athlete FROM exercises WHERE event_type = 'World Championships' AND year = 2023
        AND phase = 'final' AND discipline = 'TRA' AND level = 'senior' AND wg_id NOT IN
        (SELECT wg_id FROM exercises WHERE event_type = 'Olympic Games' AND year = 2024)""")
    assert {row[0] for row in finals} == {'GOMES Alice', 'FERREIRA Pedro', 'SAKAI Ryosuke'}
    assert (NUMBERS['finalists']['finalists'], NUMBERS['finalists']['absent']) == (16, 3)


def test_the_weeks_of_2026():
    """Six World Cups, the Europeans and the Worlds: eight different weeks."""
    if NUMBERS['weeks']['year'] == 2026:
        assert len(NUMBERS['weeks']['with_competition']) == 8
    assert all(0 <= week < NUMBERS['weeks']['weeks'] for week in NUMBERS['weeks']['with_competition'])


def test_the_written_page_has_a_section_for_each_line_of_its_table():
    lines = re.findall(r'<th scope="row"><a href="#(\w+)">', WRITING)
    assert lines == re.findall(r'<section class="vs-position" id="(\w+)">', WRITING)
    assert {f'{name}.html' for name in lines} == {file.name for file in (vision_pages.CONTENT / 'writing').iterdir()}


def test_the_opinion_is_in_the_first_person_without_a_name():
    assert 'my personal opinion, as a trampoline athlete. It is not a position of the European Trampoline' in WRITING
    assert not any('Pedro' in page for page in PAGES.values())


def test_the_group_does_not_sound_official():
    assert 'no official\nstatus in any federation' in WRITING
