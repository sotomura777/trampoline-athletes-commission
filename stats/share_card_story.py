"""The story around the results: first times, the season in numbers, the synchronised pairs and the moment to share now."""
from datetime import date


def first_times(moments, earlier_finals, rules):
    """First individual senior final and first individual senior medal, by discipline.

    earlier_finals = {(discipline, 'final' or 'medal'): year} from the official profiles: if that is earlier, we lack a result.
    """
    found = []
    for discipline in sorted({moment['discipline'] for moment in moments}):
        own = [moment for moment in moments if moment['individual'] and moment['discipline'] == discipline]
        finals = sorted((moment for moment in own if moment['final']), key=lambda moment: moment['date'])
        medals = [moment for moment in finals if moment['kind'] == 'medal']
        for name, reached in (('medal', medals), ('final', finals)):
            if not reached:
                continue
            first = reached[0]
            year = int(first['date'][:4])
            known = earlier_finals.get((discipline, name), year)
            if year < rules['first_times_from'] or known < year:
                continue
            found.append({**first, 'id': f'first-{name}-{discipline}'.lower(), 'kind': f'first_{name}',
                          'label': f'First individual {name}'})
    return found


def profile_finals(db):
    """First year with an individual senior final, and with a medal, in the official profile of each athlete."""
    found = {}
    rows = db.execute("SELECT r.wg_id, r.discipline, min(c.year) AS final_year, "
                      "min(CASE WHEN r.rank_final <= 3 THEN c.year END) AS medal_year "
                      "FROM results r JOIN competitions c USING (competition_id) "
                      "WHERE c.level = 'senior' AND r.rank_final IS NOT NULL AND r.is_team = 0 AND r.discipline IN ('TRA', 'DMT', 'TUM') "
                      'GROUP BY r.wg_id, r.discipline')
    for row in rows:
        own = found.setdefault(row['wg_id'], {})
        own[row['discipline'], 'final'] = row['final_year']
        if row['medal_year']:
            own[row['discipline'], 'medal'] = row['medal_year']
    return found


def season(moments, discipline, decimals):
    """The latest season of the athlete in the individual event of one discipline."""
    own = [moment for moment in moments if moment['individual'] and moment['discipline'] == discipline]
    if not own:
        return None
    year = max(moment['date'][:4] for moment in own)
    year_moments = [moment for moment in moments if moment['date'][:4] == year]
    own = [moment for moment in own if moment['date'][:4] == year]
    scores = [score for moment in own for score in moment['scores']]
    finals = [moment for moment in own if moment['final']]
    best = min(finals, key=lambda moment: (moment['place'], moment['importance'])) if finals else None
    summary = {
        'year': int(year),
        'competitions': len(own),
        'finals': len(finals),
        'medals': sum(moment['kind'] == 'medal' for moment in own),
        'other_medals': sum(moment['kind'] == 'medal' and not moment['individual'] for moment in year_moments),
    }
    if scores:
        summary['best_score'] = f'{max(scores):.{decimals}f}'
    if best:
        summary['best_result'] = {'value': best['value'], 'event': best['event']}
    return summary


def highlight(moments, latest_day, rules):
    """The one moment of the last weeks that the athlete most likely wants to post, with the words for the button."""
    order = {kind: index for index, kind in enumerate(rules['highlights'])}
    fresh = [moment for moment in moments
             if moment['kind'] in order and moment['date']
             and (latest_day - date.fromisoformat(moment['date'])).days <= rules['fresh_days']
             and (moment['kind'] != 'result' or moment['final'])]
    if not fresh:
        return None
    chosen = min(fresh, key=lambda moment: (order[moment['kind']], moment.get('importance', 0)))
    return {'moment': chosen['id'], 'button': rules['highlights'][chosen['kind']]}
