# Places of World Cup stages, games and continental championships

Collected by the research of 22 December 2026. One row per athlete, pair (`Name / Name`) or team and phase, each with its source.
Loaded by `database/build/place_lists.py`. Where a competition is here, the places come from here and only the marks from `../exercises/`.

| File | Covers | Source | What is missing |
|---|---|---|---|
| `world_cup_stages_1993-2013_places.csv` | 70 stages of the World Cup, 2,962 places | Official sheets, gymmedia.com, trampolin-city.de, FIT News of April 1995, federations | Many stages before 2002 have only the medals or the first ten; some stages have no published result |
| `games_and_continental_2004-2023_places.csv` | 22 competitions: Asian, Pan American and European Games, Asian and Pan American Championships, 1,245 places | Official sheets, USA Gymnastics, Wikipedia | African championships, Asian championships before 2014, and many places after the medals |

- `status`: `official`, `two_sources`, `one_source` (shown with a warning) or `disputed` (kept here, never shown).
- `in_series` = `no`: held beside a World Cup and not part of the series (double mini in Quebec and St. Petersburg 2007). No medals.
- `counts_for_medals` = `no`: the Pan American Cup of 2010. `level` = `junior`: kept here, not in the senior results.
- Trampoline in Odense 2011: only the sum of qualification and final is known, so there are no medals until an official sheet is found.
- `final 2` decides the first places of double mini and tumbling, `final 1` the others.
- An empty `wg_ids` is an athlete without a number in the official register: never join by name.
