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


def test_the_group_does_not_sound_official():
    assert 'no official\nstatus in any federation' in WRITING
