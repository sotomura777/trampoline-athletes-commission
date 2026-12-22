"""Reads the public pages of World Gymnastics and European Gymnastics. Nothing here needs a login."""
import html
import json
import re
import urllib.parse
import urllib.request

WORLD = 'https://www.gymnastics.sport'
TRAMPOLINE = 5   # number of trampoline gymnastics in the calendar of World Gymnastics
KINDS = {
    'nominative': re.compile(r'nominative.*(registration|application)', re.I),
    'definitive': re.compile(r'definitive.*(registration|application)', re.I),
    'starting_order': re.compile(r'starting[ _]order', re.I),
}
OUR_DISCIPLINES = re.compile('Trampoline|Tumbling|Double', re.I)   # the Games have the other disciplines too
PDF_LINK = re.compile(r'href="([^"]+\.pdf)"', re.I)


def get(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (results reader)'})
    with urllib.request.urlopen(request, timeout=90) as answer:
        return answer.read()


def data_of(path):
    return json.loads(get(WORLD + path))['data']


def calendar(first_day, last_day):
    return data_of(f'/api/sportevents/?from={first_day}&to={last_day}&discipline={TRAMPOLINE}') or []


def event(event_id):
    return data_of(f'/api/sportevents/{event_id}/')


def search_athletes(country, last_name):
    query = urllib.parse.urlencode({'function': 'searchBios', 'discipline': 'TRA', 'country': country, 'lastname': last_name, 'status': ''})
    found = json.loads(get(f'{WORLD}/api/athletes.php?{query}')) or []
    return [{'wg_id': row['id'], 'lastname': row['preferredlastname'], 'firstname': row['preferredfirstname'],
             'country': row['code'], 'gender': row['gender']} for row in found]


def lists_of(files):
    """Kind of list -> its title and address. Each new version replaces the one before."""
    lists = {}
    for title, url in files:
        kind = next((name for name, pattern in KINDS.items() if pattern.search(title)), None)
        if kind:
            lists[kind] = {'title': title, 'url': url}
    return lists


def world_lists(detail):
    base = f'{WORLD}/site/events/detail.php'
    return lists_of([(file['title'], urllib.parse.urljoin(base, file['url'])) for file in detail.get('files') or []])


def european_lists(page):
    links = [html.unescape(link) for link in PDF_LINK.findall(get(page).decode('utf-8', 'replace'))]
    named = [(urllib.parse.unquote(link).rsplit('/', 1)[-1].replace('_', ' '), urllib.parse.urljoin(page, link)) for link in links]
    # "Drawing of starting lots after nominative" is not a list of names; its title has no "application".
    return {kind: found for kind, found in lists_of(named).items() if kind == 'nominative'}


def results(event_id):
    """One row per athlete, pair or team of a competition, in the shape of worldgymnastics_event_results.csv."""
    rows = []
    for age in data_of(f'/api/sportevents/{event_id}/agecategories/') or []:
        if not OUR_DISCIPLINES.search(age['name']):
            continue
        for category in data_of(f'/api/sportevents/{event_id}/categories/?idDiscipline={age["iddiscipline"]}') or []:
            path = f'/api/sportevents/{event_id}/results/?ageCategory={age["id"]}&category={category["id"]}&country='
            rows += [result_row(age['name'], category['name'], result) for result in data_of(path) or []]
    return rows


def result_row(age_category, category, result):
    people = result['gymnasts']
    return {
        'age_category': age_category, 'category': category, 'result_id': result['id'], 'country': result['country'],
        'wg_ids': '|'.join(str(person['id']) for person in people),
        'gymnasts': ' / '.join(f"{person['lastname']} {person['firstname']}" for person in people),
        'rank_qualif': result['rankqualif'], 'score_qualif': result['scorequalif'],
        'rank_semifinal': result['ranksemifinal'], 'score_semifinal': result['scoresemifinal'],
        'rank_final': result['rankfinal'], 'score_final': result['scorefinal'],
    }
