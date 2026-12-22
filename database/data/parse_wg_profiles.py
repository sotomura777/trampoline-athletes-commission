"""Turns official athlete profiles (bio_detail.php, saved without scripts and images) into two CSV files of this folder.

    python3 database/data/parse_wg_profiles.py <folder with the pages> [end of the file names]

Only sport data is kept (results, year of birth, club); the personal biography stays on the source site, linked by its address.
"""
import csv
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADDRESS = 'https://www.gymnastics.sport/site/athletes/bio_detail.php?id='
PROFILE_COLUMNS = ['wg_id', 'lastname', 'firstname', 'gender', 'country', 'year_of_birth', 'club', 'profile_url']
RESULT_COLUMNS = ['wg_id', 'lastname', 'firstname', 'country', 'competition_family', 'year', 'event', 'category',
                  'rank_final', 'score_final', 'rank_qualif', 'score_qualif']
MARKS = ['Rank Final', 'Score Final', 'Rank Qualif.', 'Score Qualif.']
IDENTITY = re.compile(r'<div class=.box__title.>(.*?)</div>\s*<div class=.box__subtitle.>(.*?)</div>', re.S)
# in the order of the page: the family of competitions, one competition, one event of it
RESULT_PARTS = re.compile(r'<div class="box__title">(?P<family>.*?)</div>|<h3 class="expander__title">(?P<event>.*?)</h3>|'
                          r'<div class="card-header">\s*<strong>(?P<category>.*?)</strong>|'
                          r'<div class="col-6 text-start">(?P<label>[^<]*)</div>\s*<div class="col-6 text-start">(?P<value>[^<]*)</div>', re.S)


def words(markup):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', markup))).strip()


def between(page, start, end):
    return page[page.find(f'id="{start}"'):page.find(f'id="{end}"')]


def read_results(tab):
    """One list for each event: family, year, competition, category and the four marks."""
    rows, family, year, event = [], '', '', ''
    for part in RESULT_PARTS.finditer(tab):
        found = {name: words(text) for name, text in part.groupdict().items() if text is not None}
        if 'family' in found:
            family = found['family']
        elif 'event' in found:
            dated = re.match(r'(\d{4}) - (.*)', found['event'])
            year, event = dated.groups() if dated else ('', found['event'])
        elif 'category' in found:
            rows.append([family, year, event, found['category'], *[''] * len(MARKS)])
        elif found['label'] in MARKS:
            rows[-1][4 + MARKS.index(found['label'])] = found['value']
    return rows


def read_profile(wg_id, page):
    identity = {words(title): words(value) for title, value in IDENTITY.findall(between(page, 'tab1', 'tab2'))}
    born = re.match(r'\d{4}', identity.get('Year of birth', ''))
    name = [identity.get('Lastname', ''), identity.get('Firstname', '')]
    country = identity.get('Country', '')
    profile = [wg_id, *name, identity.get('Gender', ''), country, born.group(0) if born else '', identity.get('Club', ''), ADDRESS + wg_id]
    return profile, [[wg_id, *name, country, *row] for row in read_results(between(page, 'tab2', 'tab3'))]


def write(name, columns, rows):
    with (HERE / name).open('w', encoding='utf-8', newline='') as file:
        csv.writer(file, lineterminator='\n').writerows([columns, *rows])


def main():
    end = sys.argv[2] if len(sys.argv) > 2 else ''
    profiles, results = [], []
    for page in sorted(Path(sys.argv[1]).glob('*.html')):
        profile, own = read_profile(page.stem, page.read_text(encoding='utf-8'))
        profiles.append(profile)
        results += own
    write(f'worldgymnastics_tra_athletes_profiles{end}.csv', PROFILE_COLUMNS, profiles)
    write(f'worldgymnastics_tra_results{end}.csv', RESULT_COLUMNS, results)
    print(len(profiles), 'athletes', len(results), 'result rows')


if __name__ == '__main__':
    main()
