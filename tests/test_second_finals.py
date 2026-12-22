"""The medals of double mini and tumbling are decided in Final 2, confirmed by the owner on 22 December 2026."""


def podium(db, event_id, category):
    rows = db.execute('SELECT gymnasts FROM event_results WHERE event_id = ? AND category = ? AND rank_final <= 3 ORDER BY rank_final',
                      (event_id, category))
    return [name for name, in rows]


def places(db, family, year, category, wg_id):
    rows = db.execute('SELECT rank_final, score_final FROM v_results WHERE family = ? AND year = ? AND category = ? AND wg_id = ?',
                      (family, year, category, wg_id))
    return rows.fetchall()


def test_portuguese_medals_the_owner_approved(db):
    """Vasco Peso at the Europeans of 2026; Mariana Cascalheira, Diana Gago and Alexandra Garcia at the Europeans of 2024."""
    def result(name, event_id, category):
        return db.execute('SELECT rank_final, score_final FROM event_results WHERE gymnasts = ? AND event_id = ? AND category = ?',
                          (name, event_id, category)).fetchone()
    assert result('PESO Vasco', 18347, 'Men Tumbling') == (1, 31.4)
    assert result('CASCALHEIRA Mariana', 17273, 'Women Tumbling') == (2, 26.2)
    assert result('GAGO Diana', 17273, 'Women Double-Mini') == (2, 25.8)
    assert result('GARCIA Alexandra', 17273, 'Women Double-Mini') == (3, 24.6)


def test_the_athlete_page_reads_the_same_medal(db):
    assert places(db, 'Continental Championships', 2026, 'Men Tumbling', 40509) == [(1, 31.4)]


def test_podiums_of_the_europeans_of_2024(db):
    tumbling = [name.split()[0].upper() for name in podium(db, 17273, 'Men Tumbling')]
    assert tumbling == ['LINDHOLMER', 'ALIYEV', 'WILLERTON']
    double_mini = [name.split()[0].upper() for name in podium(db, 17273, 'Women Double-Mini')]
    assert double_mini == ['RODRIGUEZ', 'GAGO', 'GARCIA']


def test_each_corrected_final_has_one_athlete_in_each_place(db):
    corrected = [(17273, 'Men Double-Mini'), (17897, 'Men Tumbling'), (17906, 'Women Double-Mini'), (18347, 'Women Tumbling'),
                 (18465, 'Men Tumbling')]
    for event_id, category in corrected:
        rows = db.execute('SELECT rank_final FROM event_results WHERE event_id = ? AND category = ? AND rank_final <= 4 ORDER BY 1',
                          (event_id, category)).fetchall()
        assert [int(place) for place, in rows] == [1, 2, 3, 4]
