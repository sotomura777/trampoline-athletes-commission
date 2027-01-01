# The decisions of the group, as data

Changing a rule is editing one of these files and running `python3 generator/build_site.py`. No code changes.

| File | What it decides |
|---|---|
| `power_ranking.json` | Value of each competition, percent of it for each place, value for the winner, how many World Cups and continental results count, what an athlete left out by the country limit receives, seasons shown |
| `all_europe.json` | Season, teams, athletes per team, nominees per event and days of the vote (`opens` and `closes`, null while undecided) of the All-Europe Teams (`/awards`), and which results are written under each name. The nominees are the best of the power ranking |
| `competition_names.csv` | Code, name and order of the competitions in the table of the power ranking |
| `world_cup.json` | Official World Cup points per place (World Cup Rules 2025-2028, art. 16), rounds of the season and how many results count |
| `olympic_qualification_2024.json` | Rounds and places of the road to Paris 2024 |
| `olympic_cycles.csv` | Closing day of each Games since Sydney 2000. The cycle ends there |
| `record_periods.csv` | For each mark (score, execution, difficulty, time of flight, HD), the years with the same rules. Records are never compared across them |
| `medal_order.json` | Order of the competitions when medals are compared (athlete page, Legends, share cards). `E1` is the European champion of the Olympic event |
| `eras.csv` | Names, years and changes of the eras |
| `apparatus_pages.json` | The history shown on `/tra`, `/dmt` and `/tum` (each moment tied to a line of `sources/facts/history_timeline.csv`), the records and how many athletes |
| `rule_changes.json` | What `/rules` shows of the researched timeline, in which easy words, the periods and the kinds of change |
| `open_questions.json` | What `/questions` asks the community, both versions of each doubt with their source, and what was solved, with whom to thank |
| `sport_numbers.json` | Competitions, years and marks of the charts of `/stats`, the years of the codes and where a scale changed |
| `small_competitions.json` | Which competitions are not major: only for personal bests, national records and facts, and always marked |
| `leaders.json` | Marks and number of athletes on `/leaders`, and the kinds of competition left out |
| `city_names.csv` | Cities that the official results print without accents |
| `fact_watch.json` | What is counted again for each fact of `/feats` that new results can beat (`stats/fact_watch/`) |
| `fact_watch_said.json` | The count when the text of each of those facts was written. Changed by `tools/fact_news.py --accept`, after the text |
| `about_data.json` | The groups of competitions in the chart of `/data` |
| `major_competitions.json` | The kinds of major competition with a button of their own, the words that tell them and the first year of each in the record book |
| `old_names.csv` | Other spellings of champions without an official profile, in the old lists and books |
| `full_routine.json` | The lowest difficulty of a routine or pass that can be a record, women and men apart. Personal bests count every routine |
| `completed_routine.json` | When a routine counts as completed (an estimate) |
| `country_limit.json` | How many per country go through to a semifinal and a final |
| `competition_levels.csv` | Competitions that are junior or age group. All others are senior |
| `european_federations.csv` | Federations whose athletes are shown |
| `history_names.csv` | Which athlete is behind another spelling of a name in the old lists, read one by one |
| `retired.json` | Years without a senior competition after which an athlete counts as retired |
| `senior_seasons.json` | What does not make a senior season: only the years with a major senior competition count |
| `same_athlete.csv` | Athletes with two official profiles: the results of the second one go to the main one |
| `former_countries.csv` | Countries that took the place of a former one (URS, GDR, YUG...), to find an athlete in the register. With one country after it (FRG), a result counts for that one |
| `represented_country.csv` | For which country a result counts when the official results print other initials (neutral athletes, RGF), and the former countries with a line of their own (URS) |
| `country_medals.json` | Competitions whose medals count on the page of each country, and how many athletes it lists |
| `predictions.json` | Season and candidates of the predictions |
| `share_cards.json`, `world_records.csv` | Choices of the share cards and confirmed world records |

Codes of the competitions: `OG` Olympic Games, `WG` World Games, `W` World Championships, `OQ` Olympic-qualifying World Cup,
`E` European Championships, `G` European, Asian and Pan American Games, `WC` other World Cups, `C` other continental championships.
