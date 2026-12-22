"""An athlete counts as retired after some years without a senior competition: the official register keeps many of them as active."""
from read_rules import rule_json


def mark_retired(db):
    """Changes `status` from active to retired, and says in `retired_by_rule` that it was this rule and not the official register."""
    years = rule_json('retired.json')['years_without_a_senior_competition']
    latest, = db.execute('SELECT MAX(year) FROM competitions').fetchone()
    stopped = [wg_id for wg_id, last in last_senior_year(db).items() if latest - last >= years]
    db.execute('ALTER TABLE athletes ADD COLUMN retired_by_rule INTEGER NOT NULL DEFAULT 0')
    db.executemany("UPDATE athletes SET status = 'retired', retired_by_rule = 1 WHERE wg_id = ? AND status = 'active'",
                   [(wg_id,) for wg_id in stopped])


SENIOR_YEARS = """SELECT wg_ids, year FROM event_results WHERE level = 'senior' AND wg_ids IS NOT NULL
    UNION SELECT wg_id, year FROM exercises WHERE level = 'senior' AND wg_id IS NOT NULL"""


def last_senior_year(db):
    """{wg_id: year}, from the athlete profiles, the results of each competition and the result books, small competitions included."""
    last = dict(db.execute('''SELECT wg_id, MAX(year) FROM results JOIN competitions USING (competition_id)
        WHERE level = 'senior' GROUP BY wg_id'''))
    for members, year in db.execute(SENIOR_YEARS):
        for member in str(members).split('|'):
            if member.isdigit() and year > last.get(int(member), 0):
                last[int(member)] = year
    return last
