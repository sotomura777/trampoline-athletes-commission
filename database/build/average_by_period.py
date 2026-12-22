"""Average score of the completed voluntary routines, one for each period with the same rules for the total score.
Scores under different rules are never put in one average (decided by the owner on 22 December 2026)."""
from collections import defaultdict

from record_periods import period_of

GENDERS = ('Women', 'Men')


def save_average_by_period(db):
    scores = defaultdict(list)
    rows = db.execute('SELECT wg_id, discipline, gender, year, total FROM major_routines WHERE completed = 1 AND compulsory = 0')
    for wg_id, discipline, gender, year, total in rows:
        period = period_of(discipline, gender, 'total', int(year)) if gender in GENDERS else None
        if period and total is not None:
            scores[int(wg_id), discipline, period].append(total)
    db.execute('''CREATE TABLE average_by_period (wg_id INTEGER, discipline TEXT, period TEXT, completed_routines INTEGER, average REAL,
        PRIMARY KEY (wg_id, discipline, period))''')
    db.executemany('INSERT INTO average_by_period VALUES (?, ?, ?, ?, ?)',
                   [(*athlete, len(totals), round(sum(totals) / len(totals), 3)) for athlete, totals in sorted(scores.items())])
