# Trampoline gymnastics database

`trampoline.sqlite` is one SQLite file with everything collected so far. It opens in any SQLite tool (DB Browser for SQLite, DBeaver, Python, R, Excel via ODBC) and can be loaded into Cloudflare D1 or Postgres later without changes to the structure.

## Tables

| Table | What one row is | Rows |
| --- | --- | --- |
| `athletes` | One athlete registered with World Gymnastics (id `wg_id`) | 9,420 |
| `competitions` | One competition (family, year, name, host country) | 132 |
| `results` | One athlete in one event of one competition: rank and total score, final and qualification | 23,316 |
| `europeans_qualification_routines` | One routine or pass in qualification at the senior European Championships 2016-2026, with execution, difficulty, time of flight, horizontal displacement, penalty and total | 2,064 |
| `acrobaticsports_champions_partial` | Champions listed on acrobaticsports.com (first page of each table only, not verified) | 352 |
| `history_competitions`, `history_places`, `history_members` | World Championships 1964-2007, World Cup Finals 1993-2008 World Games 1981-2025 and teams of the Europeans 1981-2024, team all-around of the World Championships 2018-2026: one competition, one place, one athlete of that place (a pair is two). The World Championships and World Games that `results` did not have are added to it; the winners of the World Cup Finals have a title in `world_cup_titles` | 74, 2,862, 5,899 |
| `exercises` | One exercise of a result book, 1969-2026, with its marks | 82,317 |
| `book_places` | One place of an athlete worked out from the exercises | 10,904 |
| `performances` | One completed exercise that can be a personal best or a national record, from every source, seniors only | 40,435 |
| `sources` | Where each table comes from, what it covers and its limits | 4 |
| `corrections` | Log of every manual correction applied | 0 |

Every statistic is split by `discipline` (TRA, SYN, DMT, TUM) and `gender` (Women, Men, Mixed). `is_team` marks team events. `is_olympic_event` marks individual trampoline, the only Olympic event: all senior medals count, and individual trampoline is shown apart because it counts more. Rows of `results` with no discipline are from other gymnastics disciplines found in a few profiles.

## Ready-made views

- `v_results`: results joined with athlete and competition names.
- `v_medals`: the same, only ranks 1 to 3 in finals. `v_medals_senior`: senior competitions only.
- `competitions.level` separates `senior`, `junior` and `age_group` (World Age Group Competitions). Always filter by it: senior and age-group results are never mixed.
- `v_europeans_best`: best total, difficulty, execution, time of flight and horizontal displacement per athlete and year, in the qualification since 2012, from the result books.

- `v_season_calendar`: number of competitions per year and family (from the competitions found in the downloaded profiles).
- `v_season_size`: competitions and athletes per year, discipline and gender.

## Changes that affect analysis

The changes of the rules, the format and the equipment are not a table: the researched timeline is `sources/facts/history_timeline.csv`
and what `/rules` shows of it is chosen in `rules/rule_changes.json`.

## Correcting an error

Never edit the database file by hand: it is rebuilt from the source files. Add one line to `corrections.csv` and run `python3 build_db.py`.

```
date,table_name,where_sql,column_name,new_value,reason
2026-12-20,athletes,wg_id=12345,year_of_birth,1998,Wrong year on the profile
```

The build stops if a correction matches no rows, and every correction stays listed in the `corrections` table.

## Finals of double mini and tumbling

Since 2022 there are two finals and the medals are decided in Final 2. For eight competitions the official results service gives the places of Final 1, or no
places at all. `sources/official_places_to_correct.csv` has the right places and scores, read in the result books, with the link and the page of
each one. The build writes them over the ones of the service.

## Places that only the result books have

`sources/exercises/` has every exercise of the result books (one file per year, 1969 to 2026) and becomes the table `exercises`. The official profiles
do not have the European Championships until 2014 and of 2022, the World Cups of Coimbra and Arosa 2022, nor some single results.
`build/book_places.py` works out those places from the exercises, keeps them in `book_places` and adds to `results` only what is missing: a place that
the profile already has is never changed. `sources/competitions.csv` says which competitions count for medals.

The table `event_results` (the official results of each competition, read by the ranking, the recent form, the previews and the share cards) gets the
same treatment in `build/complete_events.py`: missing competitions, events and athletes are added from the books and the lists, with the column
`source` saying where a row comes from, and the first final of double mini and tumbling counts as a final. `build/missing_numbers.py` ties to a
profile the names of a book that can only be one athlete.

## Athletes with two official profiles

World Gymnastics has a second profile, under another spelling, for some athletes who competed around 2000. `rules/same_athlete.csv` lists them
and the build moves the results of the second profile to the main one.

## Example questions

```sql
-- Stat leaders: best total at the Europeans 2026, trampoline men
SELECT athlete_name, country_code, best_total FROM v_europeans_best
WHERE year=2026 AND discipline='TRA' AND gender='Men' ORDER BY best_total DESC LIMIT 5;

-- World Championships gold medals in tumbling by country
SELECT country_code, COUNT(*) FROM v_medals
WHERE rank_final=1 AND family='World Championships' AND discipline='TUM' AND is_team=0 GROUP BY 1 ORDER BY 2 DESC;

-- Average difficulty per year, trampoline women, Europeans qualification
SELECT year, ROUND(AVG(difficulty),2) FROM europeans_qualification_routines
WHERE discipline='TRA' AND gender='Women' GROUP BY year;
```

## Known gaps

See the `sources` table and the data catalogue: no component scores outside the Europeans, no synchro or finals for the Europeans, European Championships 2016 and 2022 almost absent from World Gymnastics profiles, about 3,100 active non-European profiles not downloaded.
