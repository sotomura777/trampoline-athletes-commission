# Data contract

The shape of every file in `site/data/` that has a module in `stats/`. A change here goes with the writer, the reader and the test.

## `share_cards.json`

Written by `stats/share_cards.py`, read by `site/assets/js/share-cards/`. Rules: `database/rules/share_cards.json`,
`world_records.csv` (only confirmed ones, each with its source), `card_photos.csv` (only photos with permission) and
`european_federations.csv`.

| Key | What it is |
|---|---|
| `season` | Year of the latest World Cup series |
| `metrics[discipline][metric]` | `name`, `caption` and `decimals` of each measure |
| `athletes[wg_id]` | One card owner, European federations only |

An athlete has `first`, `last`, `country`, `country_name`, `gender` (`male`, `female`), `discipline` (`TRA`, `DMT`, `TUM`) and:

- `moments`: what can go on a card, the most important first. Each has `id`, `kind` (`world_record`, `national_best`,
  `personal_best`, `medal`, `result`), `discipline`, `label`, `value` (ready to show), `caption` and `event`.
  Bests also have `metric` and `era`.
- `bests[discipline][metric]`: `value` and `era`, to compare two athletes. Never compare different eras.
- `photos` (optional): `stand` and `flight`, paths under `/assets/img/`.
- `series_points` (optional): points in the latest World Cup series, only for the top three of an individual event.

What the bests cover: scores from every semifinal, final and (trampoline, since 2022) qualification we hold; difficulty, execution and
time of flight only from qualifications of the World Championships and European Championships. Double mini and tumbling components
come only from the European Championships. The simple first routine used until 2021 is left out.
"National best" is the highest value of that federation in these results, in one era of the rules.
