"""The name of the group: one in every page, and never the old one, which sounded like an official body."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NAME = json.loads((ROOT / 'tools/site_config.json').read_text(encoding='utf-8'))['site_name']
PAGES = sorted((ROOT / 'site').glob('*.html'))
LOGOS = [*sorted((ROOT / 'assets/logo/svg').glob('*.svg')), *sorted((ROOT / 'site/assets/logo').glob('*.svg'))]
OLD_NAME = re.compile(r"athletes'? commission(?!\.pedro)|· European Gymnastics|the commission|Executive Committee", re.IGNORECASE)


@pytest.mark.parametrize('page', PAGES, ids=lambda page: page.name)
def test_every_page_has_the_name_of_the_group(page):
    text = page.read_text(encoding='utf-8')
    assert NAME in text
    assert not OLD_NAME.search(text)


@pytest.mark.parametrize('logo', LOGOS, ids=lambda logo: f'{logo.parent.name}-{logo.name}')
def test_the_logo_files_have_the_name_of_the_group(logo):
    assert f'<title>{NAME}</title>' in logo.read_text(encoding='utf-8')


def test_links_already_shared_keep_working():
    redirects = (ROOT / 'site/_redirects').read_text(encoding='utf-8')
    assert '/commission /about 301' in redirects


def test_the_site_presents_itself_as_independent():
    home = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    assert 'Independent, started by one athlete and built by all of us.' in home
    assert 'This site is independent on purpose' in home
    assert 'Not the official site of any federation.' in home
    assert 'We are not an official body of European Gymnastics' in home
