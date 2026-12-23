"""Pages with a file of their own that keep the menu, the hero bed and the footer of the site.

The text of each page is written by hand in generator/pages/<route>.html, with {{bed}} where the bed and springs of the top go.
The menu and the footer are copied from the home page just built, so a change in the menu reaches these pages too.
Called by split_site.py. Title and description come from tools/site_pages.json ("standalone": true).
"""
import re
from pathlib import Path

import seo

CONTENT = Path(__file__).resolve().parent.parent / 'generator/pages'
STYLES = ('fonts', 'site', 'contribute', 'polish', 'anim', 'mobile')
SCRIPTS = ('lib/menu', 'contribute', 'motion', 'eras/draw', 'eras/bed', 'mobile')
MODULES = ('anim/floor-line', 'anim/page-end')


def between(html, start, end):
    """The first piece of the page from start to end, both included."""
    first = html.index(start)
    return html[first:html.index(end, first) + len(end)]


def head(title, description, path, style):
    title = f"{title} · {seo.CONFIG['site_name']}"
    address = seo.CONFIG['site_url'] + path
    styles = '\n'.join(f'<link rel="stylesheet" href="/assets/css/{name}.css">' for name in (*STYLES, style))
    robots = '' if seo.CONFIG['indexable'] else '\n<meta name="robots" content="noindex">'
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{address}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{seo.CONFIG['site_url']}/assets/img/share-group.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f23a0">{robots}
<link rel="icon" type="image/svg+xml" href="/assets/logo/symbol.svg">
<link rel="apple-touch-icon" href="/assets/logo/icon-180.png">
{styles}'''


def scripts(script):
    plain = [f'<script src="/assets/js/{name}.js"></script>' for name in SCRIPTS]
    modules = [f'<script type="module" src="/assets/js/{name}.js"></script>' for name in (*MODULES, *([script] if script else []))]
    return '\n'.join(plain + modules) + seo.body_tags()


def build(route, home):
    """One page of generator/pages/. home: the finished HTML of index.html."""
    page = seo.PAGES[route]
    content = (CONTENT / f'{route}.html').read_text(encoding='utf-8')
    return assemble(home, content, head(page['title'], page['description'], seo.path_of(route), route), route)


def assemble(home, content, head_tags, script=None):
    """The menu, the bed, the footer and the scripts around the text of a page."""
    inner_page = home[home.index('id="v-ab"'):]
    bed = between(inner_page, '<svg aria-hidden="true" class="hsvg"', '</svg>')
    content = content.replace('{{bed}}', bed)
    menu = between(home, '<header class="top', '</header>')
    footer = between(home, '<footer>', '</footer>')
    phone_menu = between(home, '<div class="msheet"', '<nav class="mnav">')
    phone_menu += between(home, '<nav class="mnav">', '</nav>').removeprefix('<nav class="mnav">')
    return f'''<!doctype html>
<html lang="en">
<head>
{head_tags}
</head>
<body>
{menu}
<main><div class="var on">
{content.strip()}
</div></main>
{footer}
{phone_menu}
{scripts(script)}
</body>
</html>
'''


def routes():
    return sorted(path.stem for path in CONTENT.glob('*.html') if re.fullmatch('[a-z]+', path.stem))
