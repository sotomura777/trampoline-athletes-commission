"""Double mini and tumbling have two finals since 2022: Final 1 chooses the best four, Final 2 decides the medals.
For some competitions the official results service gives the places of Final 1, or none. The right ones come from the result books."""
import csv

CATEGORY = {'DMT': 'Double-Mini', 'TUM': 'Tumbling'}


def use_second_finals(db, sources):
    """Writes the places and scores of Final 2 in `event_results` and in `results`. Stops if a line finds no result to correct.
    A finalist who scored zero in Final 2 may have no place in the book, and then has none here."""
    with open(sources / 'official_places_to_correct.csv', encoding='utf-8') as lines:
        for row in csv.DictReader(lines):
            category = f"{row['gender']} {CATEGORY[row['discipline']]}"
            correct_event_result(db, row, category)
            correct_profile_result(db, row, category)


def correct_event_result(db, row, category):
    changed = db.execute('UPDATE event_results SET rank_final = ?, score_final = ? WHERE event_id = ? AND category = ? AND wg_ids = ?',
                         (row['right_place'] or None, row['right_score'], row['event_id'], category, row['wg_id'])).rowcount
    assert changed == 1, f"second final without one event result: {row['event']}, {row['athlete']}"


def correct_profile_result(db, row, category):
    """The profiles have no event number: the result is the one of that year, category, place and score of Final 1."""
    changed = db.execute('''UPDATE results SET rank_final = ?, score_final = ? WHERE wg_id = ? AND category = ? AND rank_final IS ?
        AND score_final IS ? AND competition_id IN (SELECT competition_id FROM competitions WHERE year = ? AND name LIKE ? || '%')''',
        (row['right_place'] or None, row['right_score'], row['wg_id'], category,
         row['place_in_service'] or None, row['score_in_service'] or None, row['date'][:4], row['event'])).rowcount
    assert changed <= 1, f"second final with several results: {row['event']}, {row['athlete']}"
    has_profile = db.execute('SELECT 1 FROM results WHERE wg_id = ?', (row['wg_id'],)).fetchone()
    assert changed or not has_profile or not row['place_in_service'], \
        f"second final without a profile result: {row['event']}, {row['athlete']}"
