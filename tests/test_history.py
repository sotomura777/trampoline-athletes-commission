"""Places from before the official results database (database/sources/history/)."""

MOSKALENKO, KARAVAEVA = 22284, 697


def value(db, sql, *parameters):
    return db.execute(sql, parameters).fetchone()[0]


def world_titles(db, wg_id):
    return [year for year, in db.execute('''SELECT c.year FROM history_members m JOIN history_places p USING(place_id)
        JOIN history_competitions c USING(history_id)
        WHERE m.wg_id = ? AND p.rank = 1 AND p.discipline = 'TRA' AND p.kind = 'individual' AND c.family = 'World Championships'
        ORDER BY c.year''', (wg_id,))]


def test_every_source_line_is_in_the_database(db):
    assert value(db, 'SELECT COUNT(*) FROM history_places') == 1487 + 142 + 366


def test_a_pair_is_one_row_per_athlete(db):
    assert value(db, "SELECT COUNT(*) FROM history_members WHERE name LIKE '%/%' OR name LIKE '%|%'") == 0
    not_two = '''SELECT p.history_id, m.name FROM history_members m JOIN history_places p USING(place_id) WHERE p.kind = 'pair'
        GROUP BY p.place_id HAVING COUNT(*) <> 2'''
    partner_missing_in_the_source = [('the_world_games_2005', 'Masaki Hitomi'), ('the_world_games_2005', 'Ryan Weston')]
    assert sorted(db.execute(not_two)) == partner_missing_in_the_source


def test_an_athlete_has_one_place_in_each_event(db):
    assert value(db, '''SELECT COUNT(*) FROM (SELECT 1 FROM history_members JOIN history_places USING(place_id) WHERE wg_id IS NOT NULL
        GROUP BY wg_id, history_id, discipline, gender, kind, phase HAVING COUNT(*) > 1)''') == 0


def test_every_linked_athlete_exists(db):
    assert value(db, 'SELECT COUNT(*) FROM history_members WHERE wg_id NOT IN (SELECT wg_id FROM athletes)') == 0


def test_known_world_champions(db):
    assert world_titles(db, MOSKALENKO) == [1990, 1992, 1994, 1999, 2001]
    assert world_titles(db, KARAVAEVA) == [1994, 1998, 1999, 2005, 2007]


def test_places_agree_with_the_official_results(db):
    """Where both sources have the competition. Tumbling at the World Games 2022 (two finals) is still being checked."""
    different = db.execute('''SELECT c.history_id, p.discipline, p.gender, m.name, p.rank, r.rank_final
        FROM history_members m JOIN history_places p USING(place_id) JOIN history_competitions c USING(history_id)
        JOIN competitions k ON k.family = c.family AND k.year = c.year AND k.level = 'senior'
        JOIN results r ON r.competition_id = k.competition_id AND r.wg_id = m.wg_id AND r.discipline = p.discipline AND r.is_team = 0
        WHERE p.kind <> 'team' AND r.rank_final IS NOT p.rank AND NOT (c.year = 2022 AND p.discipline = 'TUM')''').fetchall()
    assert different == []
