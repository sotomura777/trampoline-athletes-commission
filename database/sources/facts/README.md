# Historical facts that are not scores

`historical_facts.csv`: the firsts, the runs of titles, the comebacks and the curiosities of the sport, collected in the research of
December 2026 from World Gymnastics, results books, federations and our own database. One line per fact, in English and Portuguese, each
with its source. Read by `stats/feats.py` for the page `/feats`.

- `status`: `official`, `counted` (counted by us in the database or the results books), `two_sources` or `one_source` (not shown).
- `european`: `yes`, `no`, `some`, or empty when the fact is about countries.
- `topic`: the question the fact answers. The groups of the page are in `database/rules/feats.json`.
- `topic` `families`: only brothers and sisters who won world titles or medals, chosen by the owner on 22 December 2026. Couples, birthdays
  and other careers go beyond names, countries and results, and are not in this file.
- What is missing: nobody publishes the skills of each routine, so the counts of triples come from the news of each competition, and a
  routine that no news mentioned may be missing. The federation says "first ever" without looking at the years before 1999.
