"""The medallists of a competition, each with the link that opens their post and a message to send them.

    python3 tools/medal_links.py 18306

Reads site/data/posts/<event_id>.json. The robot adds it to the pull request with the results. The links work once that is published.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / 'tools/site_config.json').read_text(encoding='utf-8'))['site_url']
TEXT = json.loads((ROOT / 'database/rules/competition_posts.json').read_text(encoding='utf-8'))
MEDALS = ('1st', '2nd', '3rd')


def link_of(event_id, event, wg_id):
    return f'{SITE}/preview?id={event_id}&event={event}&view=after&post={wg_id}'


def medal_links(posts):
    """Markdown, one block per event, gold first."""
    lines = []
    for event, entries in posts['events'].items():
        medallists = sorted((entry for entry in entries if entry['kind'] == 'medal'), key=lambda entry: MEDALS.index(entry['value']))
        if medallists:
            lines += ['', f'### {event.replace("-", ", ")}', '']
        for entry in medallists:
            person = posts['athletes'][str(entry['wg_id'])]
            link = link_of(posts['event_id'], event, entry['wg_id'])
            message = TEXT['message'].format(first=person['first'], event=entry['event'], link=link)
            lines.append(f"- {entry['value']}: [{person['first']} {person['last']}]({link}) ({person['country']}). Message: {message}")
    return '\n'.join(['', '## Links for the medallists', *lines]) if lines else ''


def main():
    path = ROOT / 'site/data/posts' / f'{int(sys.argv[1])}.json'
    if path.exists():
        print(medal_links(json.loads(path.read_text(encoding='utf-8'))))


if __name__ == '__main__':
    main()
