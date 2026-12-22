"""The sentences of a competition preview. Each one is a fact counted from official results, never an opinion.

A sentence only appears when its condition is met, so a quiet competition gets fewer sentences, not weaker ones.
"""
from collections import Counter

from stats.history import meetings

NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
MONTHS = 'January February March April May June July August September October November December'.split()


def ordinal(number):
    ending = 'th' if 10 <= number % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(number % 10, 'th')
    return f'{number}{ending}'


def word(number):
    return NUMBERS[number] if number < len(NUMBERS) else str(number)


def listed(items):
    items = list(items)
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def city(place):
    return place.city.title()


def verb(rival, one, pair):
    """Pairs take the plural."""
    return pair if len(rival['wg_ids']) > 1 else one


def fact(kind, sentence, rivals, events=()):
    return {'kind': kind, 'text': sentence, 'wg_ids': [wg_id for rival in rivals for wg_id in rival['wg_ids']],
            'source_event_ids': sorted({place.event_id for place in events})}


def favourite(rival, history):
    """Why this name is among the favourites."""
    last = history[-5:]
    best = min(last, key=lambda place: (place.place, -int(place.start.replace('-', ''))))
    where = f'{ordinal(best.place)} in {city(best)}'
    has = f"{rival['name']} {verb(rival, 'has', 'have')}"
    medals, finals = sum(place.place <= 3 for place in last), sum(place.reached_final for place in last)
    count = f'the last {word(len(last))} competitions'
    if len(last) == 1:
        text = f"{rival['name']} finished {where}, the only competition of the last 12 months."
    elif medals:
        text = f"{has} won {'a medal' if medals == 1 else f'{word(medals)} medals'} in {count}, best {where}."
    elif finals:
        text = f"{has} reached {'one final' if finals == 1 else f'{word(finals)} finals'} in {count}, best {where}."
    else:
        text = f'{has} a best place of {where} in {count}.'
    return fact('favourite', text, [rival], last)


def duel(one, other, histories):
    """The two sides and up to three things that can be compared."""
    first, second = histories[one['key']], histories[other['key']]
    wins, losses = meetings(first, second)
    ids = {place.event_id for place in first} & {place.event_id for place in second}
    shared = [place for place in first if place.event_id in ids]
    compared = [{'label': 'Finished ahead of the other', 'values': [wins, losses]},
                {'label': 'Form index', 'values': [one['form'], other['form']]}]
    if one['best_score'] and other['best_score']:
        compared.append({'label': 'Best score, last 12 months', 'values': [one['best_score'], other['best_score']]})
    times = 'twice' if wins + losses == 2 else f'{word(wins + losses)} times'
    if wins == losses:
        text = f"{one['name']} and {other['name']} met {times} in the last 12 months and are level, {wins}-{losses}."
    else:
        ahead, behind = (one, other) if wins > losses else (other, one)
        text = f"{ahead['name']} and {behind['name']} met {times} in the last 12 months: {max(wins, losses)}-{min(wins, losses)} for " \
               f"{ahead['name']}."
    return {'sides': [one['wg_ids'], other['wg_ids']], 'names': [one['name'], other['name']], 'compared': compared,
            **{key: value for key, value in fact('duel', text, [one, other], shared).items() if key in ('text', 'source_event_ids')}}


def strongest_group(rivals, best):
    """The qualification group with most of the best form, when it stands out."""
    count = Counter(rival['group'] for rival in best if rival['group'])
    if not count or len({rival['group'] for rival in rivals}) < 3:
        return []
    (group, most), *others = count.most_common()
    if most < 3 or (others and others[0][1] == most):
        return []
    names = [rival['name'] for rival in best if rival['group'] == group]
    return [fact('group', f'Group {group} has {word(most)} of the {word(len(best))} best form indexes: {listed(names)}.',
                 [rival for rival in best if rival['group'] == group])]


def streaks(rivals, histories):
    found = []
    for rival in rivals:
        history = histories.get(rival['key'], [])
        run = 0
        while run < len(history) and history[-run - 1].place == 1:
            run += 1
        if run >= 2:
            wins = history[-run:]
            where = listed(city(place) for place in wins)
            text = f"{rival['name']} {verb(rival, 'arrives', 'arrive')} with {word(run)} wins in a row: {where}."
            found.append(fact('streak', text, [rival], wins))
    return found


def last_winner(rivals, everything, event):
    """Who won the same World Cup the year before, if they are back."""
    for rival in rivals:
        wins = [place for place in everything.get(rival['key'], []) if place.place == 1 and place.city == event['city']
                and int(event['start'][:4]) - int(place.start[:4]) == 1 and 'World Cup' in place.event]
        if wins and 'World Cup' in event['title']:
            text = f"{rival['name']} won here in {wins[0].start[:4]} and {verb(rival, 'is', 'are')} back."
            return [fact('last_winner', text, [rival], wins)]
    return []


def returns(rivals, recent, everything):
    """Finalists of the past with no World Cup or championship in the last 12 months."""
    found = []
    for rival in rivals:
        past = everything.get(rival['key'], [])
        finals = sum(place.reached_final for place in past)
        if finals >= 2 and rival['key'] not in recent:
            last = past[-1]
            when = f'{MONTHS[int(last.start[5:7]) - 1]} {last.start[:4]}'
            text = f"{rival['name']}, with {word(finals)} major finals, {verb(rival, 'is', 'are')} back: " \
                   f'the last World Cup or championship was {city(last)}, {when}.'
            found.append((finals, fact('return', text, [rival], [last])))
    return [item for _, item in sorted(found, key=lambda pair: -pair[0])[:2]]


def home(rivals, event):
    """The best of the host country, when it is among the first eight."""
    hosts = [rival for rival in rivals if rival['country'] == event['host'] and rival['last_places']]
    if not hosts:
        return []
    best = max(hosts, key=lambda rival: rival['form'])
    rank = 1 + sum(rival['form'] > best['form'] for rival in rivals)
    if rank > 8:
        return []
    position = 'best' if rank == 1 else f'{ordinal(rank)} best'
    text = f"At home, {best['name']} {verb(best, 'has', 'have')} the {position} form index of the {len(rivals)} entered."
    return [fact('home', text, [best])]


def storylines(rivals, best, recent, everything, event):
    lines = strongest_group(rivals, best) + streaks(best, recent) + last_winner(rivals, everything, event)
    return lines + returns(rivals, recent, everything) + home(rivals, event)


