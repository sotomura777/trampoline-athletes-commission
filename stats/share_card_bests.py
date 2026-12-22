"""Best numbers of each athlete under the latest rules in which they competed. Each number has its own periods of the rules."""
from collections import defaultdict

from database.record_periods import in_words, period_of
from stats import common
from stats.share_card_results import competition_title, city_title

TEAM_FINAL = 'team final'
ONE_SOURCE = 'one source only'
METRIC_COLUMNS = {
    'score': 'total',
    'difficulty': 'difficulty',
    'execution': 'execution',
    'time_of_flight': 'time_of_flight',
}


def performances(db, rules):
    """One entry per number of the table `performances`: who, what, how much, where. The compulsory routine is left out."""
    found = []
    small = common.small_competitions(db)
    for row in db.execute('SELECT * FROM performances WHERE compulsory = 0 ORDER BY date, one_source, rowid'):
        for metric, column in METRIC_COLUMNS.items():
            period = period_of(row['discipline'], row['gender'], column, row['year'])
            if row[column] is None or not period or metric not in rules['metrics'][row['discipline']]:
                continue
            found.append({'wg_id': row['wg_id'], 'country': row['country'], 'gender': row['gender'], 'discipline': row['discipline'],
                          'metric': metric, 'value': round(row[column], 3), 'year': row['year'], 'era': period, 'event': row['event'],
                          'phase': row['phase'], 'city': row['city'], 'date': row['date'],
                          'small': (row['event'], row['city']) in small, 'one_source': bool(row['one_source'])})
    return found


def tops(found):
    """{wg_id: {discipline: {metric: best}}} in the latest period of the rules of each metric."""
    latest = {}
    for item in found:
        key = item['wg_id'], item['discipline'], item['metric']
        latest[key] = max(latest.get(key, ''), item['era'])
    top = defaultdict(lambda: defaultdict(dict))
    for item in found:
        if item['era'] != latest[item['wg_id'], item['discipline'], item['metric']]:
            continue
        own = top[item['wg_id']][item['discipline']]
        if item['metric'] not in own or item['value'] > own[item['metric']]['value']:
            own[item['metric']] = item
    return top


def national_key(item):
    return item['country'], item['gender'], item['discipline'], item['era'], item['metric']


def national_tops(found):
    """Highest value of each federation, by gender, discipline, era and metric, for the country represented on that day."""
    best = {}
    for item in found:
        best[national_key(item)] = max(best.get(national_key(item), 0), item['value'])
    return best


def show(value, decimals):
    """Two decimals as on the scoreboard, three where the old half points need them."""
    text = f'{value:.{decimals}f}'
    return text if abs(float(text) - value) < 1e-6 else f'{value:.{decimals + 1}f}'


def moments(wg_id, top, national, rules, taken):
    out = []
    for discipline, own in top.get(wg_id, {}).items():
        for metric, meta in rules['metrics'][discipline].items():
            if metric not in own or (discipline, metric) in taken:
                continue
            item = own[metric]
            is_national = national[national_key(item)] == item['value']
            event = city_title(competition_title(item['event'], rules), item['year'], item['city'])
            notes = ['team final'] * (item['phase'] == TEAM_FINAL) + [common.SMALL['words']] * item['small'] \
                + [ONE_SOURCE] * item['one_source']
            out.append({
                'id': f'{discipline}-{metric}'.lower(),
                'kind': 'national_best' if is_national else 'personal_best',
                'discipline': discipline,
                'metric': metric,
                'label': 'National best' if is_national else 'Personal best',
                'value': show(item['value'], meta['decimals']),
                'caption': meta['caption'],
                'event': ', '.join([event, *notes]),
                'era': in_words(item['era']),
                'date': item['date'],
            })
    return sorted(out, key=lambda moment: moment['kind'] != 'national_best')


def for_duel(wg_id, top, rules):
    """The numbers two athletes can be compared on: same discipline, same period of the rules."""
    out = {}
    for discipline, own in top.get(wg_id, {}).items():
        out[discipline] = {
            metric: show(item['value'], rules['metrics'][discipline][metric]['decimals']) for metric, item in own.items()
        }
        out[discipline]['era'] = {metric: in_words(item['era']) for metric, item in own.items()}
        small = [metric for metric, item in own.items() if item['small']]
        if small:
            out[discipline]['small'] = small
    return out
