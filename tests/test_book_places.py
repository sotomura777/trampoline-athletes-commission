"""Places that only the result books have (database/build/book_lists.py and book_places.py)."""
import sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'database'))
from build import book_lists  # noqa: E402

PEDRO_FERREIRA, GANCHINHO, MERINO, PACHECO, RAQUEL_PINTO = 30376, 18104, 22585, 23151, 30358
Row = namedtuple('Row', 'athlete wg_id country rank score printed_total')
NOTHING = float('nan')
DIFFERENT_PLACES = 8


def value(db, sql, *parameters):
    return db.execute(sql, parameters).fetchone()[0]


def place(db, wg_id, competition, category):
    return db.execute('''SELECT CAST(rank_final AS INTEGER) FROM results JOIN competitions USING(competition_id)
        WHERE wg_id = ? AND name LIKE ? || '%' AND category = ? AND level = 'senior' ''', (wg_id, competition, category)).fetchall()


def test_medals_that_no_profile_had(db):
    """Result books of Coimbra 2022 (page 88 and before) and of the European Championships of 2006, 2008 and 2012."""
    assert place(db, PEDRO_FERREIRA, 'FIG World Cup 2022 COIMBRA', 'Men Individual') == [(2,)]
    assert place(db, GANCHINHO, 'European Championships 2006', 'Men Synchro') == [(2,)]
    assert place(db, MERINO, 'European Championships 2012', 'Men Synchro') == [(3,)]
    champion = '''SELECT lastname FROM v_medals_senior WHERE competition LIKE 'European Championships 2008%' AND rank_final = 1
        AND category = 'Women Double-Mini' '''
    assert value(db, champion) == 'PACHECO'


def test_the_books_agree_with_the_official_profiles(db):
    """In medals the only difference is a team of Canada in 2024 (the book gives no place, the profile says second). The others are ties
    in the last places of a final, printed one place lower, and one athlete of a regional competition."""
    different = db.execute('''SELECT b.event_id, b.category, b.rank_final, r.rank_final FROM book_places b
        JOIN results r USING(competition_id, wg_id, category) WHERE b.rank_final <> r.rank_final''').fetchall()
    assert len(set(different)) == DIFFERENT_PLACES
    assert {row for row in different if min(row[2:]) <= 3 and row[0] != 'wg18708'} == {('wg17736', 'Women Team Trampoline', 1, 2)}


def test_the_all_around_team_is_not_a_team_of_one_discipline(db):
    """World Championships 2018: one athlete per country in each discipline, one medal for all of them together."""
    assert place(db, RAQUEL_PINTO, '33rd FIG Trampoline Gymnastics World Championships', 'Women Team Tumbling') == []


def test_only_competitions_that_count_for_medals(db):
    """Loule Cup and Scalabis Cup are for personal bests and national records only (decided by the owner on 22 December 2026)."""
    small = """SELECT COUNT(*) FROM book_places WHERE event_id IN (SELECT event_id FROM exercises GROUP BY event_id
        HAVING MIN(event_type) = 'Other international competition' AND MAX(event_type) = MIN(event_type))"""
    assert value(db, small) == 0


def test_an_athlete_registered_by_a_country_he_never_represented(db):
    assert value(db, 'SELECT country_code FROM athletes WHERE wg_id = ?', MERINO) == 'POR'


def test_a_missing_place_is_worked_out_from_the_total():
    rows = [Row('A', '1', 'POR', '1', 40.0, NOTHING), Row('B', '2', 'ESP', '', 39.0, NOTHING), Row('C', '3', 'FRA', '3', 38.0, NOTHING)]
    assert [entry.place for entry in book_lists.places_of(rows)] == [1, 2, 3]


def test_no_place_is_invented_when_the_printed_ones_follow_another_order():
    rows = [Row('A', '1', 'POR', '2', 40.0, NOTHING), Row('B', '2', 'ESP', '', 39.0, NOTHING)]
    assert [entry.place for entry in book_lists.places_of(rows)] == [2, None]


def test_finalists_of_an_old_list_are_the_ones_with_more_exercises():
    rows = [Row('A', '1', 'POR', '1', 20.0, NOTHING)] * 3 + [Row('B', '2', 'ESP', '2', 25.0, NOTHING)] * 2
    assert [entry.name for entry in book_lists.final_places({'all exercises': rows})] == ['A']
