# Exercises of the result books

One file per year, one row per exercise, closed by the research of 22 December 2026: 111,538 exercises of 257 competitions. Loaded by
`database/build/exercises.py`; the places come out of it in `database/build/book_places.py`, except for the
competitions of `../places/`.

| Covers | Source | What is missing |
|---|---|---|
| European Championships 1969-2012 and European Youth Championships 1972-1998 | Result books of European Gymnastics | The places of the teams and the tumbling medals of 1987, 1995 and 1997 are in `../history/` |
| Olympic Games 2000-2016 | Olympedia and result books | |
| World Championships 1966-2001 | Result sheets published by USA Gymnastics | Whole lists of 1988, 1990 and 1992, and parts of others: `../partial_lists.csv` |
| World Championships 2003, 2005, 2007 and World Cup Finals 2002-2008 | Official timing sheets | |
| 64 more competitions of 2002-2026: World Cup stages, games and continental championships outside Europe, World Age Group Competitions | Official result sheets; five games from Wikipedia | `exercise_type`; most World Cup stages before 2014 |
| 124 competitions of 2009-2026 | Result books of World Gymnastics and European Gymnastics | 42 competitions have only totals (`../competitions.csv`, `what_we_have`) |

- `2026_age_groups.csv` is apart only to keep each file under 5 MB: the World Age Group Competitions and the Junior Worlds of Nanjing.
- `age_group` = `B`: the B competition held beside the Worlds of 1972, which gives no place.
- Join by `wg_id`. A pair is one row: `123|456`, in the order of the names; `123|` means that the second one is not in the official register.
- `event_type` = `Other international competition` (Loule Cup, Scalabis Cup...) counts only for personal bests and national records.
- `check` says how each row was verified. Not for a best mark: `interrupted`, `not verified` and `printed total differs from the sum`.
- `one source: ...` inside `check`: no official sheet was found, and the site shows the mark with a warning.
- `execution worked out` and `flight time worked out`: what is left of the printed total.
- Until 2021 the first exercise of a senior qualification in trampoline and synchronised is the compulsory one. Where the sheet does not
  name it, `exercise_type` is empty here and the build fills it in.
- A score of zero is a failed exercise or one not done. In trampoline and synchronised from 2022 to 2024 the second exercise was optional,
  so its zeros are almost all exercises not done: never count them as failed. No average counts zeros.
- `team all-around final`: one exercise in each of the eight events, a team event of its own, never a team of one discipline.
- `qualification 2` and `semifinal` are the same phase. `final 2` decides the medals of double mini and tumbling since 2022.
- `printed_again`: the book prints the same exercise twice. The build leaves the second one out.
- Marks of different eras are not comparable (`database/rules/record_periods.csv`).
- The athlete with number 24076 is shown only as "R. Y.", as in the official register.
