# Entry lists of the competitions

Collected by `collect.py` from the official pages, once a day (`.github/workflows/collect.yml`). Never edit the CSV files by hand.

| File | One row is |
|---|---|
| `calendar.csv` | A competition we follow, with the days its lists close |
| `files.csv` | An official list already read, with its address. A new version has a new address, and is read again |
| `definitive_<year>.csv` | How many athletes (pairs in synchronised) a country enters in one event |
| `nominative_<year>.csv` | An athlete entered in one event. In synchronised, the two of a pair share country and `entry` |
| `changes_<year>.csv` | Someone who came in or went out between two versions of a list |

On the days of a competition and the day after, the robot looks every hour. While the competition runs it only takes the events whose
final has a winner, and the pull request says so. The day after the last one, it takes everything.

Results of new competitions go to `database/sources/results/<year>.csv`, in the shape of `database/data/worldgymnastics_event_results.csv`.

- **Coverage:** World Cups and World Championships from October 2026. European Championships need the address of their page in
  `database/rules/collection.json`. Definitive lists of European Championships are not read. The first full year is 2027.
- **Starting order:** read for World Cups. When it is newer than the nominative list, it is the one that counts, because late changes are
  only made there. The draw of World Championships and Europeans, by country, and the hours of the groups are not read yet.
- **Who is who:** the number on the lists is the licence, not `wg_id`. `athletes.py` joins by name, country and year of birth. Names shared
  by two athletes are settled in `database/rules/same_names.csv`.
- **Privacy:** licence numbers and years of birth are used to read the lists and not saved. Juniors on the European lists are skipped.
- **Problems** (a row not read, an unknown athlete, two lists that disagree) are written in the report of the pull request.
