"""One athlete, one id: World Gymnastics has a second profile for some athletes who competed around 2000, under another spelling."""
from read_rules import rule_rows


def join_second_profiles(db):
    """Moves the results of each second profile to the main one. The second profile stays in `athletes`, without results."""
    for row in rule_rows('same_athlete.csv'):
        second, main = int(row['second_profile']), int(row['wg_id'])
        db.execute('UPDATE history_members SET wg_id = ? WHERE wg_id = ?', (main, second))
        db.execute('''DELETE FROM results WHERE wg_id = ? AND EXISTS (SELECT 1 FROM results main WHERE main.wg_id = ?
            AND main.competition_id = results.competition_id AND main.category = results.category)''', (second, main))
        db.execute('UPDATE results SET wg_id = ? WHERE wg_id = ?', (main, second))
        db.execute("""UPDATE athletes SET status = 'retired' WHERE wg_id = ?
            AND (SELECT status FROM athletes WHERE wg_id = ?) = 'retired'""", (main, second))
