"""The blog: every text has its page, its place in the list and links that exist; the pages it replaced lead to it."""
import re
from pathlib import Path

import seo
import vision_pages

SITE = Path(__file__).resolve().parent.parent / 'site'
FRONT = (SITE / 'vision.html').read_text(encoding='utf-8')


def test_every_text_has_a_page_and_is_listed_once():
    for text in vision_pages.TEXTS:
        address = vision_pages.address_of(text)
        page = (SITE / f'{address}.html').read_text(encoding='utf-8')
        assert FRONT.count(f'href="/{address}"') == 1
        assert f'<title>{text["title"]} · ' in page
        assert '{{' not in page
    assert '{{' not in FRONT


def test_no_text_is_left_without_its_line_in_the_list():
    bodies = {path.stem for path in vision_pages.CONTENT.glob('*.html')} - {'front', 'text'}
    assert bodies == {text['slug'] for text in vision_pages.TEXTS}


def test_the_links_of_the_texts_lead_to_pages_that_exist():
    for text in vision_pages.TEXTS:
        body = (vision_pages.CONTENT / f'{text["slug"]}.html').read_text(encoding='utf-8')
        assert all(link in seo.PAGES for link in re.findall(r'href="/([^"]*)"', body))


def test_the_proposals_left_the_site():
    home = (SITE / 'index.html').read_text(encoding='utf-8')
    redirects = (SITE / '_redirects').read_text(encoding='utf-8')
    for route in vision_pages.MOVED:
        assert route not in seo.PAGES
        assert f'href="/{route}"' not in home
        assert f'/{route} /vision 301\n' in redirects


def test_the_texts_are_in_the_sitemap():
    sitemap = (SITE / 'sitemap.xml').read_text(encoding='utf-8')
    assert all(f'/{address}</loc>' in sitemap for address in vision_pages.addresses())
