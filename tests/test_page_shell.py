"""Pages with a file of their own must keep the menu and footer of the site and be reachable from it."""
import re
from pathlib import Path

import page_shell
import seo

SITE = Path(__file__).resolve().parent.parent / 'site'
HOME = (SITE / 'index.html').read_text(encoding='utf-8')


def test_every_page_with_text_is_registered_as_standalone():
    assert 'why' in page_shell.routes()
    assert all(seo.PAGES[route].get('standalone') for route in page_shell.routes())


def test_the_page_has_the_menu_and_footer_of_the_home_page():
    page = page_shell.build('why', HOME)
    for start, end in (('<header class="top', '</header>'), ('<nav class="mnav">', '</nav>'), ('<footer>', '</footer>')):
        assert page.count(start) == 1
        assert page_shell.between(page, start, end) == page_shell.between(HOME, start, end)
    assert '{{' not in page


def test_the_links_of_the_text_lead_to_pages_that_exist():
    text = (page_shell.CONTENT / 'why.html').read_text(encoding='utf-8')
    links = re.findall(r'href="/([a-z]*)"', text)
    assert links and all(link in seo.PAGES for link in links)


def test_the_page_is_in_the_menus_and_the_footer():
    menus = (('<nav class="nav">', '</nav>'), ('id="msheet"', '<nav class="mnav">'), ('<footer>', '</footer>'))
    for start, end in menus:
        assert page_shell.between(HOME, start, end).count('href="/why"') == 1
