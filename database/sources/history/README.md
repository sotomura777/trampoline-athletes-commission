# Places from before the official results database

Collected by hand and by script in the research of December 2026. One row per place: an athlete, a pair (`Name / Name`) or a team
(country only). Every row has its own source address. Loaded by `database/build/history.py`.

| File | Covers | Source | What is missing |
|---|---|---|---|
| `world_championships_1964-2007_top8.csv` | All the World Championships from 1964 to 2007, up to 8 places | Official sheets since 2003, USA Gymnastics archive, Wikipedia, the-sports.org, InterSportStats | Members of most teams without a medal and of ten medal teams of 1986 to 1990; some scores before 2001 |
| `world_cup_finals_1993-2008_medals.csv` | The nine World Cup Finals: medals until 2000, first 8 places from 2002 | Official timing sheets from 2002, Wikipedia until 2000 | Names of the pairs and scores until 2000 |
| `world_games_1981-2025_places.csv` | All the World Games. Trampoline individual until 1997 | World Gymnastics results, result book of 2022, Wikipedia until 1997 | Two partners in 2005 |
| `european_championships_1981-2022_teams.csv` | Teams of the Europeans from 1981 to 2014 and of 2022, and the tumbling medals of 1987, 1995 and 1997 | Result books of European Gymnastics; tumbling from published lists | Before 1981 there were no teams. In 2022 `score` holds ranking points. The fourth athlete of each team of 2022 who was not in the final is in medal teams only |
| `european_championships_2021-2024_teams.csv` | Teams of 2021 (men's double mini) and 2024, first five places, with the athlete who was in the team and not in the final | Result books | The other teams of 2021. The junior teams of 2024 are in the file and the build leaves them out |
| `world_championships_2018-2026_team_all_around.csv` | Team all-around of the World Championships since it began in 2018, first five places | Result books | Places from the sixth on |

- `wg_id`: the number in the file when the source gives it. If not, the build looks for it by name, gender, country and age, and leaves it
  empty when it finds none or more than one. Other spellings are settled in `database/rules/history_names.csv`, and the countries that
  took the place of a former one in `former_countries.csv`. Before 1990 almost nobody is in the official register.
- Scores of different years are not comparable, because the rules changed (`database/rules/record_periods.csv`).
- `history_competitions.in_results = 1`: `results` already had the competition. The other World Championships and World Games are added to it by
  the build, and so are the World Cup Finals, except the winners: they are the champions of the circuit (`world_cup_titles`).
- `status`: `official`, `two_sources`, `one_source` (shown with a warning) or `disputed` (not shown). `other_sources`: what else was read.
- Teams have their members since 1982, in the order of `wg_ids`. A team printed by country only has no members.
- The collection scripts stay with the research files.
