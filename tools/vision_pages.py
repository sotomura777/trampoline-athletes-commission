"""The blog of the group: /vision, with the newest text in front, and one page per text (/vision/<slug>).

A new text is a line at the top of generator/vision/texts.json and its body in generator/vision/<slug>.html.
Nothing goes there before the owner approves it: the opinions are the athletes', never ours.
Called by split_site.py.
"""
import html
import json
from pathlib import Path

import page_shell
import seo

CONTENT = Path(__file__).resolve().parent.parent / 'generator/vision'
TEXTS = json.loads((CONTENT / 'texts.json').read_text(encoding='utf-8'))
MOVED = ('roadmap', 'submit', 'proposals')


def address_of(text):
    return f'vision/{text["slug"]}'


def addresses():
    return [address_of(text) for text in TEXTS]


def fill(template, values):
    """Each {{name}} of the template takes its value; {{bed}} is left for page_shell."""
    for name, value in values.items():
        template = template.replace('{{' + name + '}}', value)
    return template


def words(text):
    return {name: html.escape(text[name], quote=False) for name in ('theme', 'title', 'summary')} | {'link': '/' + address_of(text)}


def row(text):
    return fill('<li><a href="{{link}}"><span class="vs-theme">{{theme}}</span><h3>{{title}}</h3><p>{{summary}}</p></a></li>', words(text))


def front_page(home):
    page = seo.PAGES['vision']
    template = (CONTENT / 'front.html').read_text(encoding='utf-8')
    content = fill(template, words(TEXTS[0]) | {'others': '\n'.join(map(row, TEXTS[1:]))})
    return page_shell.assemble(home, content, page_shell.head(page['title'], page['description'], '/vision', 'vision'))


def text_page(home, text, following):
    template = (CONTENT / 'text.html').read_text(encoding='utf-8')
    body = (CONTENT / f'{text["slug"]}.html').read_text(encoding='utf-8').strip()
    ahead = {f'next_{name}': value for name, value in words(following).items()}
    content = fill(template, words(text) | ahead | {'body': body})
    return page_shell.assemble(home, content, page_shell.head(text['title'], text['summary'], '/' + address_of(text), 'vision'))


def build(home):
    """Address -> finished page. home: the finished HTML of index.html."""
    pages = {'vision': front_page(home)}
    for place, text in enumerate(TEXTS):
        pages[address_of(text)] = text_page(home, text, TEXTS[(place + 1) % len(TEXTS)])
    return pages


def redirects():
    """The pages the blog replaced: their old addresses lead to it."""
    return ''.join(f'/{route} /vision 301\n' for route in MOVED)
