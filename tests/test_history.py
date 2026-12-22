"""Places from before the official results database (database/sources/history/)."""

MOSKALENKO, KARAVAEVA, GANCHINHO = 22284, 697, 18104
PEDRO_FERREIRA, RUBEN_TAVARES, DIOGO_CABRAL = 30376, 40522, 56028


def value(db, sql, *parameters):
    return db.execute(sql, parameters).fetchone()[0]


def world_titles(db, wg_id):
    return [year for year, in db.execute('''SELECT c.year FROM history_members m JOIN history_places p USING(place_id)
        JOIN history_competitions c USING(history_id)
        WHERE m.wg_id = ? AND p.rank = 1 AND p.discipline = 'TRA' AND p.kind = 'individual' AND c.family = 'World Championships'
        ORDER BY c.year''', (wg_id,))]


def test_every_source_line_is_in_the_database(db):
    assert value(db, 'SELECT COUNT(*) FROM history_places') == 1745 + 264 + 366 + 504 + 33 + 35   # the junior teams of 2024 are left out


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
    """Where both sources have the competition."""
    different = db.execute('''SELECT c.history_id, p.discipline, p.gender, m.name, p.rank, r.rank_final
        FROM history_members m JOIN history_places p USING(place_id) JOIN history_competitions c USING(history_id)
        JOIN competitions k ON k.family = c.family AND k.year = c.year AND k.level = 'senior'
        JOIN results r ON r.competition_id = k.competition_id AND r.wg_id = m.wg_id AND r.discipline = p.discipline AND r.is_team = 0
        WHERE p.kind <> 'team' AND p.status <> 'disputed' AND r.rank_final IS NOT p.rank''').fetchall()
    assert different == []


def test_old_world_titles_count_in_the_results(db):
    gold = """SELECT COUNT(*) FROM v_medals_senior
        WHERE wg_id = ? AND rank_final = 1 AND category LIKE '% Individual' AND family = 'World Championships'"""
    assert value(db, gold, MOSKALENKO) == 5
    assert value(db, gold, KARAVAEVA) == 5   # 2007 was already in the official profile and counts once


def test_no_competition_is_added_twice(db):
    assert value(db, """SELECT COUNT(*) FROM (SELECT 1 FROM competitions WHERE family IN ('World Championships', 'The World Games')
        AND level = 'senior' GROUP BY family, year HAVING COUNT(*) > 1 AND family = 'The World Games')""") == 0
    years = [year for year, in db.execute("SELECT year FROM competitions WHERE family = 'World Championships' AND year < 2008")]
    assert len(years) == len(set(years))


def test_double_mini_and_tumbling_of_1976_are_not_swapped(db):
    """USA Gymnastics: Leigh Hennessy, double mini world champion in 1976 and 1978."""
    titles = db.execute("""SELECT history_id, discipline FROM history_members JOIN history_places USING(place_id)
        WHERE name = 'Leigh Hennessy' AND rank = 1 ORDER BY history_id""").fetchall()
    assert titles == [('world_championships_1976', 'DMT'), ('world_championships_1978', 'DMT')]


def test_two_profiles_of_one_athlete_are_one(db):
    """Nikolai and Mikalai Kazak are the same athlete, written in Russian and in Belarusian."""
    assert value(db, 'SELECT COUNT(*) FROM results WHERE wg_id = 64201') == 0
    medals = db.execute("""SELECT year FROM v_medals_senior WHERE wg_id = 62587 AND category = 'Men Individual' AND year < 2005
        AND family IN ('World Championships', 'The World Games') ORDER BY year""").fetchall()
    assert medals == [(1994,), (1997,), (1998,), (1999,)]


def test_the_winner_of_a_world_cup_final_is_the_champion_of_the_circuit(db):
    """Decided by the owner on 22 December 2026: a title of its own, not a medal. The five titles of Irina Karavaeva."""
    titles = "SELECT year FROM world_cup_titles WHERE wg_id = ? AND category = 'Women Individual' ORDER BY year"
    assert [year for year, in db.execute(titles, (KARAVAEVA,))] == [1997, 1999, 2000, 2002, 2004]
    assert value(db, """SELECT COUNT(*) FROM results JOIN competitions USING(competition_id)
        WHERE name LIKE 'World Cup Final%' AND rank_final = 1""") == 0


def test_second_and_third_of_a_world_cup_final_have_world_cup_medals(db):
    """Togliatti 2008, official sheet: bronze of Diogo Ganchinho and Nuno Merino in synchronised."""
    found = db.execute("""SELECT rank_final, family, results.status FROM results JOIN competitions USING(competition_id)
        WHERE wg_id = ? AND name LIKE 'World Cup Final 2008%' AND category = 'Men Synchro'""", (GANCHINHO,)).fetchall()
    assert found == [(3, 'World Cup', 'official')]


def test_a_disputed_place_is_not_in_the_results(db):
    disputed = "SELECT m.name FROM history_members m JOIN history_places USING(place_id) WHERE status = 'disputed'"
    assert sorted(name for name, in db.execute(disputed)) == [
        'Charlene van der Merwe', 'Daisuke Nakata', 'Joao Marques', 'Linda Dinkelmann', 'Malgorzata Poplawska', 'Markus Kubicka',
        'Muriel Boudsocq', 'Nuno Lico', 'Yosuke Kataoka']
    assert value(db, "SELECT COUNT(*) FROM results WHERE status = 'disputed'") == 0
    joao_marques, nuno_merino = 13367, 22585   # Odense 2001: the sheet and the published list name different pairs in 5th
    for wg_id in (joao_marques, nuno_merino):
        assert value(db, """SELECT COUNT(*) FROM results JOIN competitions USING(competition_id) WHERE wg_id = ? AND year = 2001
            AND family = 'World Championships' AND category = 'Men Synchro' AND rank_final IS NOT NULL""", wg_id) == 0


def test_the_bronze_of_women_tumbling_in_1966_is_canadian(db):
    """Sheet of Lafayette 1966, read in the second round of the research."""
    found = db.execute("""SELECT m.name, p.country FROM history_members m JOIN history_places p USING(place_id)
        JOIN history_competitions c USING(history_id)
        WHERE c.year = 1966 AND p.discipline = 'TUM' AND p.gender = 'Women' AND p.rank = 3""").fetchall()
    assert found == [('Susan McDonnell', 'CAN')]


def test_a_part_of_a_list_gives_no_place_of_its_own(db):
    """Only ten of the 49 men of the tumbling of 1999 are in the sheet: no place of the qualification is worked out from them."""
    assert value(db, """SELECT COUNT(rank_qualif) FROM results JOIN competitions USING(competition_id)
        WHERE year = 1999 AND family = 'World Championships' AND category = 'Men Tumbling'""") == 0


def team_places(db, wg_id, competition, category):
    return [place for place, in db.execute("""SELECT rank_final FROM results JOIN competitions USING(competition_id)
        WHERE wg_id = ? AND name LIKE '%' || ? || '%' AND category = ? AND level = 'senior'""", (wg_id, competition, category))]


def test_every_athlete_of_a_medal_team_has_the_medal(db):
    """Medallists pages of the result books: Nanjing 2026 (page 250), Rimini 2022 (page 151) and Sochi 2021 (page 63)."""
    assert team_places(db, PEDRO_FERREIRA, 'NANJING', 'Team All-Around') == [3]
    assert team_places(db, RUBEN_TAVARES, 'RIMINI', 'Men Team Trampoline') == [2]
    assert team_places(db, DIOGO_CABRAL, 'SOCHI', 'Men Team Double-Mini') == [2]


def test_the_team_all_around_belongs_to_the_trampoline_world_championships(db):
    """In 2021 and 2022 the profiles also have World Championships of acrobatic gymnastics."""
    found = db.execute("""SELECT year, COUNT(DISTINCT competition_id) FROM results JOIN competitions USING(competition_id)
        WHERE category = 'Team All-Around' GROUP BY year""").fetchall()
    assert found == [(year, 1) for year in (2018, 2019, 2021, 2022, 2023, 2025, 2026)]
    assert team_places(db, DIOGO_CABRAL, 'BAKU', 'Team All-Around') == [4]


def test_a_reserve_has_no_medal_of_the_team_all_around(db):
    """Confirmed by the owner on 22 December 2026: only the athletes who compete receive the medal."""
    francisca_pinto, comfort_yeates, jaydon_paddock, jake_taddei = 68388, 60999, 39935, 90204
    for reserve in (francisca_pinto, comfort_yeates, jaydon_paddock, jake_taddei):
        assert db.execute("""SELECT COUNT(*) FROM results WHERE wg_id = ? AND category = 'Team All-Around' AND rank_final <= 3""",
                          (reserve,)).fetchone() == (0,)
    medallists = db.execute("""SELECT COUNT(*) FROM v_medals_senior WHERE category = 'Team All-Around' AND year = 2026
        AND rank_final = 3""").fetchone()
    assert medallists == (9,)
