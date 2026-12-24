# Historical facts that are not scores

`historical_facts.csv`: the firsts, the runs of titles, the comebacks and the curiosities of the sport, collected in the research of
December 2026 from World Gymnastics, results books, federations and our own database. One line per fact, in English and Portuguese, each
with its source. Read by `stats/feats.py` for the page `/feats`.

- `status`: `official`, `counted` (counted by us in the database or the results books), `two_sources` or `one_source` (not shown).
- `european`: `yes`, `no`, `some`, or empty when the fact is about countries.
- `topic`: the question the fact answers. The groups of the page are in `database/rules/feats.json`.
- `topic` `families`: only brothers and sisters who won world titles or medals, chosen by the owner on 22 December 2026. Couples, birthdays
  and other careers go beyond names, countries and results, and are not in this file.
- Left out by the owner on 24 December 2026: the ten titles of China at the Asian Games, and Bryony Page from 9th in the semifinal to the
  world title of 2023. China had three athletes in front and only two can go to the final, so Page went in as 8th: it was not a comeback.
- What is missing: nobody publishes the skills of each routine, so the counts of triples come from the news of each competition, and a
  routine that no news mentioned may be missing. The federation says "first ever" without looking at the years before 1999.

When new results beat a fact, `tools/fact_news.py` says so (`database/rules/fact_watch.json` has what it counts, 78 of the facts and panels). Not
watched: what no result sheet tells (who did a skill first, how many triples), closed stories and the families. The runs of completed
routines are counted since 2009 and without team finals, so a new record there may be told late.

`history_timeline.csv`: 131 changes of the sport between 1886 and 2026 (equipment, format, difficulty, execution, competitions,
organisation), from the same research, each with its reason, its source and how sure we are (`confidence`). Read by `stats/apparatus.py`.
Rules printed in a code or norm are `printed rule`, the rest is `reported` or `seen in the scores`. Years that the sources do not give are said so.

`european_champions_without_book.csv`: the four European tumbling titles (1987 women and men, 1995 and 1997 men) that no result list in the
database has, so that the count of titles is complete. One source each. Read by `stats/apparatus.py`.

`world_cup_stages_1991-2013_coverage.csv`: the 88 stages of the World Cup calendar of those years and how much is known of each one (`known`:
`medals`, `part` or `nothing`), from the same research. The stages with nothing are what `/questions` asks for. Read by `stats/open_questions.py`.

`body_comparisons.csv`: the measurements of other people and the things the gymnasts are compared with in the first part of `/feats` (a
giraffe, a fighter jet, the 200 metres, the first trampoline), collected on 24 December 2026, each with its unit and source. Two come from
Wikipedia pages, and the age of 83 has one source. Read by `stats/body_facts.py`; the words are in `database/rules/body_facts.json`.
