"""Do the facts of /feats still say the truth? Each one that the database can count is counted again and compared with what the page says.

database/rules/fact_watch.json has what to count for each fact, and fact_watch_said.json the result when its text was written. A different
result means that new data beat the fact. Nothing here changes the site: tools/fact_news.py tells the owner, and the
text changes after his yes.
"""
import json
from functools import cached_property

from stats import common
from stats.fact_watch import careers, countries, finals, marks, titles

MODULES = (titles, countries, marks, careers)
RULES = 'fact_watch.json'
SAID = 'fact_watch_said.json'


class Data:
    """What the measures read, each part only once."""

    def __init__(self, db):
        self.db = db
        self.names = finals.Names(db)

    @cached_property
    def finals(self):
        return finals.collect(self.db, self.names)

    @cached_property
    def performances(self):
        rows = self.db.execute('SELECT * FROM performances ORDER BY date, one_source, rowid')
        return [dict(row) for row in rows]


def measure(name):
    return next(getattr(module, name) for module in MODULES if hasattr(module, name))


def count(watch, data):
    """The result now, in the shape of `said`."""
    value, who = measure(watch['measure'])(data, **watch.get('with', {}))
    return {'value': value, 'who': dict(sorted(who.items()))}


def news(db, only=None):
    """[(watch, said, now)] of the facts that are no longer what the page says. said: None for a watch that is new."""
    data, said = Data(db), common.rule_json(SAID)
    found = []
    for watch in common.rule_json(RULES)['watches']:
        if only is None or watch['id'] in only:
            now, before = count(watch, data), said.get(watch['id'])
            if now != before:
                found.append((watch, before, now))
    return found


def write_said(results):
    lines = [f'  {json.dumps(name)}: {json.dumps(result, ensure_ascii=False)}' for name, result in results.items()]
    (common.ROOT / 'database/rules' / SAID).write_text('{\n' + ',\n'.join(lines) + '\n}\n', encoding='utf-8')
