"""The changes of the rules, the format and the equipment, by discipline, each told twice: one easy sentence and the technical detail.

What is shown, in which words and in which order of periods is chosen in database/rules/rule_changes.json. Each choice is tied to a line of
the researched timeline (database/sources/facts/history_timeline.csv), which has the detail, the reason and the sources.
Writes site/data/rule_changes.json.
"""
import re
from urllib.parse import urlparse

from stats import common
from stats.apparatus import read_facts

DISCIPLINES = ('TRA', 'SYN', 'DMT', 'TUM')
NOT_FOUND = 'not found'


def line_of(change, timeline):
    """The one line of the timeline that a choice points to."""
    wanted = change['timeline']
    found = [row for row in timeline if all(row[key] == wanted[key] for key in ('date', 'topic', 'discipline'))
             and row['fact_en'].startswith(wanted.get('starts', ''))]
    if len(found) != 1:
        raise ValueError(f"{len(found)} lines of the timeline for {change['easy']!r}")
    return found[0]


def year_of(date):
    return int(date[:4])


def years_in_words(row):
    first, last = year_of(row['date']), year_of(row['until'] or row['date'])
    return str(first) if first == last else f'{first} to {last}'


def one_source(printed, rules):
    """A web address with the name of who wrote it, one of our files of result books, or the printed document as it is."""
    address = re.match(r'https?://\S+', printed)
    if not address:
        return {'name': rules['result_books'] if re.match(r'\S+\.csv', printed) else printed}
    host = urlparse(address.group(0)).netloc.removeprefix('www.')
    return {'name': rules['source_names'].get(host, host), 'url': address.group(0)}


def sources_of(printed, rules):
    found = []
    for part in filter(None, printed.split(' ; ')):
        source = one_source(part.strip(), rules)
        if source not in found:
            found.append(source)
    return numbered(found)


def numbered(sources):
    """Two documents of the same publisher are told apart by a number."""
    names = [source['name'] for source in sources]
    found = []
    for place, source in enumerate(sources):
        name = source['name']
        found.append(source | {'name': f'{name} ({names[:place].count(name) + 1})'} if names.count(name) > 1 else source)
    return found


def reason_of(row, rules):
    """Why it changed, or that no reason was found. The first known rule of an event has nothing to explain."""
    if row['reason_en'] and row['reason_kind'] in rules['reasons']:
        return {'text': rules['reasons'][row['reason_kind']] + row['reason_en'], 'sources': sources_of(row['reason_source'], rules)}
    return {'text': 'We found no official reason.', 'sources': []} if row['reason_kind'] == NOT_FOUND else None


def card(change, row, rules):
    kind = next(key for key, one in rules['kinds'].items() if row['topic'] in one['topics'])
    content = {'years': years_in_words(row), 'kind': kind, 'easy': change['easy'], 'detail': row['fact_en'],
               'reading': change.get('reading'), 'why': reason_of(row, rules), 'checked': rules['checked'][row['evidence']],
               'sources': sources_of(row['source'], rules)}
    return {key: value for key, value in content.items() if value}


def disciplines_of(row):
    return DISCIPLINES if row['discipline'] == 'all' else row['discipline'].split(';')


def collect():
    rules = common.rule_json('rule_changes.json')
    timeline = read_facts('history_timeline.csv')
    chosen = [(change, line_of(change, timeline)) for change in rules['changes']]
    chosen.sort(key=lambda pair: pair[1]['date'], reverse=True)
    content = {'kinds': {key: one['name'] for key, one in rules['kinds'].items()}, 'changes': [], 'disciplines': {}}
    content['changes'] = [card(change, row, rules) for change, row in chosen]
    for discipline in DISCIPLINES:
        places = [(place, year_of(row['date'])) for place, (_, row) in enumerate(chosen) if discipline in disciplines_of(row)]
        content['disciplines'][discipline] = periods(places, rules['periods'])
    return content


def periods(places, rules):
    """The changes of one discipline, the newest period first. `places` are positions in the list of changes, with the year."""
    shown = []
    before = float('inf')
    for period in rules:
        inside = [place for place, year in places if period['from'] <= year < before]
        before = period['from']
        if inside:
            shown.append({'title': period['title'], 'changes': inside})
    return shown


def build():
    return common.write_site_data('rule_changes.json', collect())
