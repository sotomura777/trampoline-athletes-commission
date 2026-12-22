"""Every exercise of the result books: database/sources/exercises/, one file per year. Table `exercises`, one row per athlete or pair.

`printed_again` marks an exercise that the book prints twice: it stays in the source and does not enter the table.
"""
import pandas as pd

NUMBERS = ['execution', 'difficulty', 'time_of_flight', 'horizontal_displacement', 'synchronisation', 'penalty', 'bonus', 'score',
           'printed_total']
COLUMNS = ['event_id', 'year', 'date', 'event', 'event_type', 'city', 'level', 'age_group', 'discipline', 'gender', 'entry', 'phase',
           'rank', 'athlete', 'country', 'wg_id', 'exercise_no', 'exercise_type', *NUMBERS, 'elements', 'check', 'page', 'source']
ONLY_TOTAL = 'total'   # exercise_no where the book prints only the sum of the exercises


def read_exercises(folder):
    files = [pd.read_csv(path, dtype=str, keep_default_na=False) for path in sorted(folder.glob('*.csv'))]
    exercises = pd.concat(files, ignore_index=True).fillna('')
    exercises = exercises[exercises.printed_again == ''].reindex(columns=COLUMNS, fill_value='').reset_index(drop=True)
    for column in ('year', 'exercise_no', *NUMBERS):
        exercises[column] = pd.to_numeric(exercises[column].replace({'': None, ONLY_TOTAL: None}))
    no_number = exercises.event_id == ''   # one competition of its kind in that year
    exercises.loc[no_number, 'event_id'] = (exercises.event.str.lower().str.replace(' ', '_') + '_' + exercises.year.astype(str))[no_number]
    return exercises


def save_exercises(db, folder):
    exercises = read_exercises(folder)
    exercises.to_sql('exercises', db, index=False)
    db.execute('CREATE INDEX i_exercises ON exercises(event_id, discipline, gender)')
    return exercises
