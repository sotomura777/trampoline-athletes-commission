"""The menu: every page has one home, and pages with example content are in no menu, no sitemap and no search engine."""
import re
from pathlib import Path

import seo
import site_menu

ROOT = Path(__file__).resolve().parent.parent
IN_MENU = [page['route'] for group in site_menu.MENU['groups'] for page in group['pages']]
HIDDEN = {route for route, page in seo.PAGES.items() if page.get('hidden')}
# reached from the links of another page, which is the one in the menu
INSIDE = {route: page['inside'] for route, page in seo.PAGES.items() if 'inside' in page}


def test_every_page_has_one_place():
    footer_only = {page['route'] for page in site_menu.MENU['footer']} - set(IN_MENU)
    assert len(IN_MENU) == len(set(IN_MENU))
    assert set(IN_MENU) | footer_only | HIDDEN | set(INSIDE) | {'home'} == set(seo.PAGES)
    assert not HIDDEN & (set(IN_MENU) | footer_only)


def test_a_page_inside_another_is_linked_from_it():
    for route, home in INSIDE.items():
        assert home in IN_MENU and route not in IN_MENU
        assert f'href="{seo.path_of(route)}"' in (ROOT / f'site/{home}.html').read_text(encoding='utf-8')


def test_the_site_shows_that_menu():
    page = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    desktop = page[page.index('<nav class="nav">'):]
    desktop = desktop[:desktop.index('</nav>')]
    assert re.findall('data-r="([a-z]+)"', desktop) == ['home', *IN_MENU]


def test_the_tab_of_each_group_is_one_of_its_pages():
    tabs = {tab['route'] for tab in site_menu.MENU['phone_tabs']}
    for group in site_menu.MENU['groups']:
        if 'tab' in group:
            assert group['tab'] in tabs and group['tab'] in [page['route'] for page in group['pages']]


def test_hidden_pages_stay_out_of_search_engines():
    sitemap = seo.sitemap([])
    headers = seo.hidden_pages_headers()
    for route in HIDDEN:
        assert seo.path_of(route) + '<' not in sitemap
        assert f'\n{seo.path_of(route)}\n  X-Robots-Tag: noindex' in headers


def test_the_phone_sheet_has_every_page():
    assert re.findall('data-r="([a-z]+)"', site_menu.phone_sheet()) == IN_MENU


def test_no_page_claims_to_be_the_home_page():
    """index.html is served at every address: a canonical link written in it would send all of them to the home page."""
    page = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    assert 'rel="canonical"' not in page
    assert "canonical.href=TAC_URL+path" in (ROOT / 'site/assets/js/site.js').read_text(encoding='utf-8')


def test_titles_and_descriptions_are_unique():
    shown = [page for route, page in seo.PAGES.items() if route not in HIDDEN]
    for key in ('title', 'description'):
        assert len({page[key] for page in shown}) == len(shown)
