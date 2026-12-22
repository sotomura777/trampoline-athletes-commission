"""Takes the junior results out of competitions that the athlete profiles file as senior.

Some championships had seniors and juniors in one event. The profiles do not say which is which, but the results by event do.
The junior rows move to a competition of their own, in the junior family of the same kind.
"""
import pandas as pd

JUNIOR_FAMILY = {'Continental Championships': 'Junior Continental Championships', 'World Championships': 'Junior World Championships',
                 'Other Regional Championships / Games': 'Junior Continental Championships'}
SCORES = ['score_qualif', 'score_final']


def results_by_member(event_results):
    """One row per athlete: a pair or a team is a single row in the source, with the ids joined by |."""
    rows = event_results.dropna(subset=['wg_ids']).copy()
    rows['wg_id'] = rows.wg_ids.astype(str).str.split('|')
    rows = rows.explode('wg_id')
    rows['wg_id'] = pd.to_numeric(rows.wg_id, errors='coerce')
    rows = rows.dropna(subset=['wg_id']).astype({'wg_id': int})
    return rows[['event_id', 'year', 'category', 'wg_id', 'level', *SCORES]]


def event_of_each_competition(results, competitions, members):
    """The event that shares most results with the competition: same athlete, year, category and score."""
    seniors = competitions.loc[competitions['level'].isin(['senior', 'regional']), ['competition_id', 'year']]
    known = results[['competition_id', 'category', 'wg_id', *SCORES]].dropna(subset=SCORES, how='all')
    known = known.merge(seniors, on='competition_id')
    shared = known.merge(members, on=['year', 'category', 'wg_id', *SCORES])
    counts = shared.groupby(['competition_id', 'event_id']).size().reset_index(name='shared')
    return counts.sort_values('shared').drop_duplicates('competition_id', keep='last')[['competition_id', 'event_id']]


def junior_rows(results, competitions, members):
    """Index of the results whose athlete has no senior entry in that event and category."""
    events = event_of_each_competition(results, competitions, members)
    levels = members.groupby(['event_id', 'category', 'wg_id'])['level'].agg(set).reset_index()
    linked = results[['competition_id', 'category', 'wg_id']].reset_index().merge(events, on='competition_id')
    linked = linked.merge(levels, on=['event_id', 'category', 'wg_id'])
    return linked.loc[linked['level'].map(lambda found: 'senior' not in found), 'index']


def separate_juniors(results, competitions, event_results):
    """Returns (results, competitions) with every junior result in a junior competition."""
    results, competitions = results.copy(), competitions.copy()
    juniors = junior_rows(results, competitions, results_by_member(event_results))
    with_juniors = set(results.loc[juniors, 'competition_id'])
    with_seniors = set(results.drop(juniors).competition_id)
    only_juniors = competitions.competition_id.isin(with_juniors - with_seniors)
    competitions.loc[only_juniors, 'level'] = 'junior'
    mixed = competitions[competitions.competition_id.isin(with_juniors & with_seniors)]
    unknown = mixed[~mixed.family.isin(JUNIOR_FAMILY)]
    assert unknown.empty, f'juniors inside a senior competition of another kind: {list(unknown.name)}'
    twins = mixed.assign(family=mixed.family.map(JUNIOR_FAMILY), level='junior')
    first_id = competitions.competition_id.max() + 1
    twins['competition_id'] = range(first_id, first_id + len(twins))
    new_id = dict(zip(mixed.competition_id, twins.competition_id))
    results.loc[juniors, 'competition_id'] = results.loc[juniors, 'competition_id'].replace(new_id)
    return results, pd.concat([competitions, twins], ignore_index=True)
