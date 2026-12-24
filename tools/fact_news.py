"""Which facts of /feats did the new data beat? Written in Portuguese, for the owner. It changes no page.

    python3 tools/fact_news.py                      what changed, with the text on the page and the new count
    python3 tools/fact_news.py --accept <id> ...    the text was rewritten: from now on compare with today's count

The robot adds it to the pull request with the results of a competition, and GitHub shows it on every pull request. It reads
database/trampoline.sqlite, so build the site first. After the owner's yes: change the text of the fact in
database/sources/facts/historical_facts.csv (or database/rules/body_facts.json), then run it with --accept.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stats import common, fact_watch, feats  # noqa: E402

BODY = 'body:'   # the panels of the first part of /feats, whose numbers come from the database by themselves
NAMES_SHOWN = 6


def written(number):
    return str(number).replace('.', ',')


def names(who):
    shown = list(who.values())[:NAMES_SHOWN]
    return ', '.join(shown) + (f' e mais {len(who) - NAMES_SHOWN}' if len(who) > NAMES_SHOWN else '')


def differences(before, now):
    """What is in one count and not in the other."""
    came_in = {who: words for who, words in now['who'].items() if before['who'].get(who) != words}
    went_out = {who: words for who, words in before['who'].items() if who not in now['who']}
    lines = [f"  - Contagem: {written(now['value'])} (antes {written(before['value'])})"]
    return lines + [f'  - {title}: {names(found)}' for title, found in (('Agora', came_in), ('Deixa de estar', went_out)) if found]


def text_of(fact, facts):
    if fact.startswith(BODY):
        return f'Quadro "{fact.removeprefix(BODY)}" do início da página', None
    return facts[fact]['title_pt'], facts[fact]['fact_pt']


def report(news):
    """Markdown. Nothing when every fact still holds."""
    if not news:
        return ''
    facts = {row['id']: row for row in feats.read_facts()}
    lines = ['', '## Factos do site a rever', '', 'Estes factos da página /feats já não batem certo com os resultados. '
             'O texto da página só muda depois de o aprovares.', '']
    for watch, before, now in news:
        title, text = text_of(watch['fact'], facts)
        lines.append(f"- **{title}** (`{watch['id']}`)")
        lines += [f'  - Na página: {text}'] if text else []
        lines += differences(before or {'value': '?', 'who': {}}, now)
    return '\n'.join(lines)


def accept(db, ids):
    unknown = set(ids) - {watch['id'] for watch in common.rule_json(fact_watch.RULES)['watches']}
    if unknown:
        raise SystemExit(f'No such watch: {", ".join(sorted(unknown))}')
    said = common.rule_json(fact_watch.SAID)
    said |= {watch['id']: now for watch, _, now in fact_watch.news(db, ids)}
    fact_watch.write_said(said)


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument('--accept', nargs='+', metavar='id', help='the texts of these facts are up to date')
    chosen = options.parse_args()
    if chosen.accept:
        accept(common.database(), chosen.accept)
    else:
        print(report(fact_watch.news(common.database())))


if __name__ == '__main__':
    main()
