# Data contract

The shape of every file in `site/data/`. Whoever writes a file and whoever reads it both follow this page.
Changing a shape means changing this page, the writer, the reader and the test in the same commit.

## Rules for new files

- JSON with named keys: `{"place": 3}`, never a list where the meaning depends on the position.
- One file per statistic, 300 KB at most. What grows with the number of athletes is one small file per athlete: `site/data/athletes/<wg_id>.json`.
- A page downloads only the files it draws.
- Athletes are identified by `wg_id` and competitions by `event_id`. Names are only for display.
- Every file says where it comes from and what it covers: `{"updated": "2026-12-21", "coverage": "...", "estimated": false, "rows": [...]}`.

## Files

| File | Written by | Read by |
|---|---|---|
| `site/data/athletes.js` | `generator/build_site.py`, through `tools/split_site.py` | `site/assets/js/site.js` |
| `site/data/bests/<wg_id>.json`, `site/data/national_records/<country>.json` | `stats/personal_bests.py` | `site/assets/js/bests/` |
| `site/data/share_cards.json`, `site/data/share_card_bests/<gender>.json`, `site/data/share_cards/<wg_id>.json` | `stats/share_cards.py` | `site/assets/js/share-cards/window.js` |
| `site/data/previews/<event_id>.json` | `stats/competition_preview.py` | `/preview` and the posts of the group |
| `site/data/posts/<event_id>.json` | `stats/competition_posts.py` | `/preview`, "Were you there?" |
| `site/data/country_medals.json` | `stats/country_medals.py` | `site/assets/js/country-medals.js` (`/countries`) |
| `site/data/world/country_medals.json` | `stats/country_medals.py` | `site/assets/js/country-medals.js` (`/countries`, outside Europe) |
| `site/data/all_europe.json` | `stats/all_europe.py` | `site/assets/js/awards.js` (`/awards`) and `worker/awards.js` |
| `site/data/legends.json` | `stats/legends.py` | `site/assets/js/legends.js` (`/legends`) |
| `site/data/apparatus.json` | `stats/apparatus.py` | `generator/apparatus/sections.py`, when the site is built (`/tra`, `/dmt`, `/tum`) |
| `site/data/leaders.json` | `stats/leaders.py` | `site/assets/js/leaders.js` (`/leaders`) |
| `site/data/rule_changes.json` | `stats/rule_changes.py` | `site/assets/js/rule-changes.js` (`/rules`) |
| `site/data/sport_numbers.json` | `stats/sport_numbers.py` | `site/assets/js/numbers/page.js` (`/stats`, `/tra`, `/dmt`, `/tum`) |
| `site/data/record_book.json` | `stats/record_book.py` | `site/assets/js/record-book.js` (`/records`) |
| `site/data/represented.json` | `stats/country_medals.py` | `site/assets/js/result-notes.js` (`/athlete`) |
| `site/data/one_source.json` | `stats/one_source.py` | `site/assets/js/result-notes.js` (`/athlete`) |
| `site/data/senior_seasons.json` | `stats/senior_seasons.py` | `site/assets/js/seasons.js` (`/athlete`) |
| `site/data/feats.json` | `stats/feats.py` | `site/assets/js/feats.js` (`/feats`) |
| `site/data/body_facts.json` | `stats/body_facts.py` | `site/assets/js/feats/body.js` (`/feats`) |
| `site/data/vision.json` | `stats/vision.py` | `tools/vision_pages.py`, when the site is built (`/vision/in-writing`) |
| `site/data/open_questions.json` | `stats/open_questions.py` | `site/assets/js/questions.js` (`/questions`) and `worker/answers.js` |
| `site/data/photos.json` | `tools/photos/build.py` | `site/assets/js/photos.js`, `site/assets/js/eras/people.js` |

### `site/data/athletes.js` (to be retired)

One 1.6 MB script that every page of `index.html` downloads whole. It predates the rules above. Do not add keys to it:
a new statistic goes in a file of its own.

It sets `window.TAC_DATA`. Lists are read by position; the order is written here because the code does not say it.
`athlete index` is the position of the athlete in `A`. `null` means the source has no value.

| Key | Content | Shape |
|---|---|---|
| `A` | Athletes of European federations | `[wg_id, name, country, "W" or "M", year of birth or 0, 1 if retired, length of the first name]` |
| `C` | Competitions | `[year, index in F, name]` |
| `F` | Families of competitions | text |
| `K` | Categories | text |
| `R` | Results, by athlete index | `[index in C, index in K, final place, final score, qualification place, qualification score]` |
| `E` | Best marks at each Europeans, by `wg_id` | `[year, discipline, total, difficulty, execution, time of flight, horizontal displacement]` |
| `M` | Best marks of each Europeans, by year + discipline + gender (`2016DMTM`) | `[total, difficulty, execution, time of flight, horizontal displacement]` |
| `CN` | Country names, by code | text |
| `EF` | Completed routines (estimate), by `wg_id`: every exercise of the qualification, semifinal and final of the major competitions since 2009 | `["y", "c" or "a" (year, cycle, all time), period, routines, completed, % completed, average of the completed (years only)]`, or `["p", period with the same rules, completed routines, average]` |
| `WS` | World Cup series titles, by `wg_id` | `[season, category]`, and `1` at the end when only one source gives it |
| `QT` | Times left out by the limit per country, by `wg_id` | `[year, competition, category, phase missed, place]` |
| `RF` | Last five individual competitions, by `wg_id` | `[date, competition, city, place, phase, score]` |
| `WR` | World Cup race | `{season, cats}`, defined in `site_race.py` |
| `OQ` | Road to Paris 2024 | `{cats, rounds}`, defined in `site_olympic.py` |
| `PD` | Predictions: contests, categories and candidates | `{season, contests, cats, cands, candsEU, picks}`, defined in `site_predict.py` |

`period` is `2017-2024`, or `2025-` while the rule is in use. Each mark has its own: `database/rules/record_periods.csv`.

### `site/data/country_medals.json`

Senior medals of each European federation; `site/data/world/country_medals.json` has the same shape for the others. A result counts for the country the athlete represented on that day; a pair or a team is one medal.

`countries` → country code → `{"name", "athletes", "finals", "total": {"gold", "silver", "bronze"}, "one_source", "medals", "best"}`

- `one_source`: how many of these medals only one source gives

- `medals`: discipline (`TRA`, `SYN`, `DMT`, `TUM`, or `TEAM` for every team event) → `Women`, `Men` or `Mixed` → `{"gold", "silver", "bronze"}`.
  A discipline or a gender without medals is left out.
- `best`: the athletes with most medals for this country (`athletes_shown` of `database/rules/country_medals.json`):
  `{"wg_id", "name", "gender", "born", "disciplines", "finals", "gold", "silver", "bronze"}`.

`elsewhere` (only in the European file): code → name of the federations that are in the other file.

A former country with a name in `database/rules/represented_country.csv` (`URS`) has an entry of its own.

### `site/data/represented.json`

`athletes` → `wg_id` → `[{"competition_id", "category", "country"}]`: only the results in which the athlete represented another country than today.
`competition_id` is only valid for the site built with it: it is the same as `data-competition` in the results of the athlete page.

### `site/data/one_source.json`

`athletes` → `wg_id` → `[{"competition_id", "category"}]`: results from before the official service that only one source gives, shown with a warning.
Only European federations; the files of `world_athletes/` say it in each result.
`competition_id` as in `represented.json`.

### `site/data/senior_seasons.json`

`coverage`, `estimated` and `athletes` → `wg_id` → `{"seasons", "first", "last"}`: how many years have at least one major senior competition,
and the first and the last of them. The years between without one are not in `seasons`. Athletes of the whole world; who is not in the file has none.
What does not count: `database/rules/senior_seasons.json`.

### `site/data/photos.json`

Photos of athletes. Written by `tools/photos/build.py` from `database/sources/photos.csv`.
Read by `site/assets/js/photos.js` (select screen, golden cards, legends) and `site/assets/js/eras/people.js` (eras story).

An object with one entry per athlete. The key is the World Gymnastics id (`wg_id`), as text.

| Key | What it is | When |
| --- | --- | --- |
| `portrait` | photo of the athlete on the ground: a picture and its `credit` | if there is one |
| `flight` | photo in the air: a picture with `turn` and `size`, and its `credit` | if there is one |
| `sequence` | one jump in real photos: `frames`, a list of pictures with `turn` and `size` in the order of the jump, and one `credit` | if there is one |
| `thumb` | small picture without dots, for lists | always |

- picture: `src` (address in the site), `width`, `height` in pixels.
- `turn`: how far the body is turned in the photo, in degrees. 0 is standing up, 180 is head down, negative turns to the left.
- `size`: height of the picture as a share of the height of the same athlete standing up.
- `credit`: `author`, `licence`, `licence_url` (empty for public domain) and `source`, the page of the original photo
  (empty for a photo sent by the athlete).

Only photos with a free licence (Creative Commons BY or BY-SA, or public domain) or sent by the athlete enter the list.
The edited versions of BY-SA photos keep that licence, and the credit is shown next to the photo.

### `site/data/share_cards.json`, `site/data/share_card_bests/female.json`, `site/data/share_card_bests/male.json` and `site/data/share_cards/<wg_id>.json`

Written by `stats/share_cards.py`, read by `site/assets/js/share-cards/`. Rules: `database/rules/share_cards.json`,
`world_records.csv` (only confirmed ones, each with its source) and `european_federations.csv`. The first file is the list used to
choose a rival; the small one is loaded when the card of that athlete is opened. Photos come from `site/data/photos.json`.

| Key | What it is |
|---|---|
| `season` | Year of the latest World Cup series |
| `final_places` | Places in a final |
| `metrics[discipline][metric]` | `name`, `caption` and `decimals` of each measure |
| `athletes[wg_id]` | One athlete, European federations only |

An athlete has `first`, `last`, `country`, `country_name`, `gender` (`male`, `female`), `discipline` (`TRA`, `DMT`, `TUM`) and:

- `also_trampoline` (optional): the main discipline is another one, but the athlete has trampoline bests, so can be the partner of a pair.
- `bests[discipline]`, in the file of the gender (`{wg_id: bests}`), loaded with the window: `era[metric]`, the years with the same rules for that measure, and the best `score`, `difficulty`, `execution` and `time_of_flight`, ready to show.
  Compare a measure only when its `era` is the same. `small` (optional): the measures whose best comes from a smaller competition.
- `series_points` (optional): points in the latest World Cup series, only for the top three of an individual event.

The small file has `moments`: what can go on a card, the most important first. Each has `id`, `kind` (`world_record`, `national_best`,
`personal_best`, `medal`, `result`), `discipline`, `label`, `value` (ready to show), `caption` and `event`.
Bests also have `metric` and `era`. `first_final` and `first_medal` are the first individual ones in our results since 2018, left out
when the official profile shows an earlier one. The small file also has:

- `pairs`: the latest synchronised results, shaped like a moment, with `partner` (`id`, `first`, `last`, `country`).
- `season` (or `null`): the individual event in the latest year: `year`, `competitions`, `finals`, `medals`, `other_medals` (synchro and
  teams) and, when there is one, `best_score` and `best_result` (`value`, `event`).
- `highlight` (or `null`): the `moment` (its `id`) of the last weeks to share now, and the words of the `button`.

What the bests cover: the table `performances` of the database, the same as the personal bests and national records below. The compulsory
routine used until 2021 is left out.

### `site/data/bests/<wg_id>.json` and `site/data/national_records/<country>.json`

Written by `stats/personal_bests.py`, read by `site/assets/js/bests/`. One small file per athlete (`bests`) and per federation
(`records`), of the whole world, loaded when the athlete or the country is opened. Each entry is the best mark of one period of the
rules (`database/rules/record_periods.csv`):

| Key | What it is |
|---|---|
| `discipline` | `TRA`, `DMT`, `TUM` |
| `mark` | `total`, `execution`, `difficulty`, `time_of_flight`, `horizontal_displacement` |
| `period` | Years with the same rules for that mark: `2017-2024`, or `2025-` while they are in use. Different periods are never compared |
| `compulsory` | What the compulsory routine asked for, or `null` for the voluntary one |
| `value`, `event`, `year` | The mark and the competition where it was first reached |
| `phase` | `qualification`, `semifinal`, `final`, `team final`, `team all-around final`, or `null` when the competition had one list |
| `small` | `true` when it was a smaller competition, not one of the major ones (`database/rules/small_competitions.json`): the page always says so. Otherwise absent |
| `one_source` | `true` when no official sheet confirms the mark: the page always says so. Otherwise absent |
| `gender`, `wg_id`, `name` | Only in the records: who did it, for the country represented on that day. `wg_id` is `null` when the athlete has no page |

Seniors since 2009. Competitions that are not major count here and in no other statistic. Not used: exercises that the book does not let us
verify, and interrupted trampoline exercises (estimated, `database/rules/completed_routine.json`). National records of execution, time of
flight and horizontal displacement also leave out much easier routines (`database/rules/full_routine.json`): a federation may have none.
"National best" is the highest value of that federation in these results, in one period of the rules.

### `site/data/world/index.json` and `site/data/world_athletes/<wg_id>.json`

Athletes of the federations outside Europe. Written by `stats/world_athletes.py`, read by `site/assets/js/world/athletes.js`.
The list is downloaded when somebody searches or opens an athlete who is not in `athletes.js`; the small file, when that athlete is opened.

The list has `athletes`: `id`, `name`, `first` (letters of the first name), `country`, `gender` (`W`, `M`), `results` (how many) and, when
known, `born` and `retired` (1). `leaders`: `<discipline>-<female|male>-<active|retired>` → the `wg_id` of the eight best of the whole
world, Europe included, in the order of `database/rules/medal_order.json`.

The small file has:

- `results`: `competition_id` (as in `represented.json`), `category`, `final`, `final_score`, `qualification`, `qualification_score`, and
  `one_source` (`true`) when only one source gives it.
- `best_results`: up to five senior finals, medals first: `place`, `event`, `year`, `competition`.
- `form`, `left_out`, `completed_routines`, `series_titles` (each only when there is something): the same rows as `RF`, `QT`, `EF` and `WS`
  of `athletes.js`, from `stats/athlete_extras.py`. They are lists read by position while the athlete page is in the prototype.

### `site/data/world_ranking.json`

The power ranking of every federation. Written by `stats/power_ranking.py`, read by the ranking page.
The points are the ones that count: `best_results_that_count` of `database/rules/power_ranking.json` says how many World Cups and continental
results enter the total of a season.

`seasons` → year → event (`Men Individual`...) → `athletes`: the first ten, `{"wg_ids", "name", "country", "points"}` (a pair has two
`wg_ids`), and `countries`: the first ten, `{"country", "points"}`, with the points of all their athletes.

### `site/data/all_europe.json`

The nominees of the All-Europe Teams of the season, for the vote of `/awards`. Written by `stats/all_europe.py`, rules:
`database/rules/all_europe.json`. `{"season", "coverage", "estimated", "voting", "teams", "athletes_per_team", "disciplines"}`.

- `voting`: `{"opens", "closes"}`, moments in UTC (`2027-01-31T23:59:59Z`), or null while the days are not decided: nobody can vote then.
- `teams`: the names of the teams, the first is the best.
- `disciplines`: `{"code", "name", "events"}`. An event: `id` (the name of the event in the results), `gender` and `nominees`, in the order
  of the power ranking. A nominee: `id` (the `wg_id`, two joined by `-` for a pair: what a vote sends), `athletes` (`{"wg_id", "first",
  "last"}`), `country`, `points` (of the power ranking) and `honours`, the best results of the season already in words.

The votes are on the server (`worker/awards.js`), never in a file.

### `site/data/legends.json`

The golden cards of `/legends`: retired athletes of the whole world with a senior medal. Written by `stats/legends.py`, how many:
`database/rules/legends.json`. `shown_first`: how many cards are shown before the button for the others.

`disciplines` → discipline (`TRA`, `SYN`, `DMT`, `TUM`) → `Women`, `Men` or `Mixed` → cards, the first is the best.
A card: `athletes` (`{"wg_id", "first", "last"}`, two for a pair; `wg_id` is null for a champion of before the official profiles), `country`, `from`, `to` (years with finals), `finals`, `gold`, `silver`,
`bronze` and, in trampoline, `teams` (the medals of the team events, only when there are some). Trampoline counts the individual event only.

### `site/data/apparatus.json`

The history, records and reference athletes of `/tra`, `/dmt` and `/tum`. Written by `stats/apparatus.py`, read by the build, not by the browser.

`lowest_difficulty`: discipline → `Women` and `Men` → difficulty below which the execution of a routine is not a record. `TRA`, `DMT`, `TUM` → `milestones` (`year`, `title`,
`text`), `records` and `athletes` (`wg_id`, `name`, `country`, `from`, `to`). A record: `name`, `Women` and `Men` → `value`, `holders`
(`wg_id` or null, `name`, `country`, the first to reach it comes first) and, for a mark, `rules` (in words) and in each holder `event` and `year`.
The record of titles has `first`, the year of the first world champion of the discipline.

### `site/data/leaders.json`

The boards of `/leaders`: the best marks of the season, every phase of the major senior competitions. Written by `stats/leaders.py`; what is shown:
`database/rules/leaders.json`. `season`; `competitions` → kind (`all`, `olympics`, `worlds`, `europeans`,
`world_cups`: `database/rules/major_competitions.json`; a kind without results in the season is absent) → `TRA`, `SYN`, `DMT`, `TUM` → `Women`, `Men` or `Mixed`
(synchronised only) → boards in the order of the page. A board: `mark`, `lines` (the best first) and `tied` (how many more have the last value).
A line: `place` (equal marks share it), `athletes` (`wg_id` or null, `name`; two for a pair), `country`, `value`, `bar` (length of the bar,
percent), `event` and `city` (may be empty).

### `site/data/rule_changes.json`

The timeline of `/rules`. Written by `stats/rule_changes.py`; what is shown: `database/rules/rule_changes.json`, tied to
`database/sources/facts/history_timeline.csv`. `kinds`: `score`, `format`, `equipment` → name. `changes`: the newest first. A change: `years`
(in words), `kind`, `easy`, `detail`, `checked` (how we know it), `sources` and, when there is one, `reading` (how to read the results) and
`why` (`text`, `sources`). A source: `name` and, on the web, `url`. `disciplines`: `TRA`, `SYN`, `DMT`, `TUM` → periods, the newest first →
`title` and `changes` (positions in the list `changes`).

### `site/data/sport_numbers.json`

The charts of `/stats` and of the pages of each apparatus. Written by `stats/sport_numbers.py`; what is shown:
`database/rules/sport_numbers.json`. `worlds`, `europeans`, `olympics`, `world_cups` and `all` → `name`, `notes` (year → words), `whole_year`
(true when a year has several competitions: an athlete counts once, with the best of the year) and
`disciplines` → `TRA`, `SYN`, `DMT`, `TUM` → `evolution` and `scores` (charts) and `top` (`from`, `to`, `Women` and `Men` → `country`, `places`).
A chart: `name`, `years`, `Women` and `Men` (one value per year, null when it is not known), `parts` (positions of the years that share a
scale: the line breaks between two parts) and `codes` (years of a new Code of Points).

### `site/data/record_book.json`

The table of `/records`. Written by `stats/record_book.py`. `competitions` → `all`, `olympics`, `worlds`, `europeans` and
`world_cups` (`database/rules/major_competitions.json`, with the first year of each). Every phase, team finals included, with the same rule for much easier routines as the national records.

Each is a list, the latest first, of `discipline`, `gender`, `year`, `rules` (years with the same rules for the total, in words), `compulsory`
(only in the line of the compulsory routine: what it asked for) and `marks` → `total`, `difficulty`, `execution`, `time_of_flight`,
`horizontal_displacement` → `value`, `holders` (at most two, `{"wg_id" or null, "name", "country"}` and, in `all` and
`world_cups`, `place`: the competition and the city; `one_source` (`true`) when no official sheet confirms it) and `more` (how many others have it).

### `site/data/previews/index.json`

The competitions with a preview, the latest first: `event_id`, `name` (short, as the site says it), `city`, `start` and `end` (`null` when not
known). Written by `stats/competition_preview.py`, read by `/preview`.

### `site/data/previews/<event_id>.json`

One file per competition with an official list of names. All federations are in it, not only the European ones.
Form and duels use only the 12 months before the first day; `result` is the only part that comes from the competition.

| Key | What it is |
| --- | --- |
| `updated`, `coverage`, `estimated`, `source` | day the list was read, what the file covers, `false`, and `title` and `url` of the official list |
| `event` | `event_id`, `title`, `city`, `host` (country code), `start` (first day), `end` (last day, `null` when not known) |
| `entered` | how many `athletes` and `countries` are on the list of names |
| `changes` | who came in or went out between two versions: `seen_on`, `change` (`in`, `out`), `wg_id`, `country`, `name`, `discipline`, `gender` |
| `events` | one block per `discipline` (TRA, SYN, TUM, DMT) and `gender` (Women, Men, Mixed) |

In each block of `events`:

- `entries`: best form first. `wg_ids` (two in synchronised), `name`, `country`, `group` and `start` (qualification group and place in it,
  `null` when not known), `form`, `best_score` (individual trampoline only), `last_places` (`event_id`, `city`, `start`, `place`).
- `favourites`: up to 5. `expected_final`: `wg_ids` of the best 8 forms with the limit per country of a final.
- `duels`: `sides` and `names` (two), `compared` (up to 3: `label` and the two `values`), `text`, `source_event_ids`.
- `storylines`: `kind` (`group`, `streak`, `last_winner`, `return`, `home`). Favourites and storylines have `text`, `wg_ids`, `source_event_ids`.
- `groups`: `group` and `order`, the `wg_ids` in starting order. Empty when the starting order was not read.
- `result`: `null` before the competition. Then `finalists` (`place`, `wg_ids`, `name`, `country`, `score`), `expected_finalists` and
  `expected_who_made_it`.

`form` is the average of the World Cup points of the last five places (`database/rules/form.json`). A competition missing counts zero.

### `site/data/posts/<event_id>.json`

The post each athlete can share about one competition: every athlete with a result, from every country. One file for each competition
of `previews/index.json` that has results. Written by `stats/competition_posts.py`, the words in `database/rules/competition_posts.json`.

- `event_id`, and `ending`: the last lines of every caption.
- `athletes`: `wg_id` → `first`, `last`, `country`, `gender` (`male`, `female`).
- `events`: `TRA-Men`, `SYN-Mixed`... → one entry per athlete, by name: `wg_id`, `kind` (`medal`, `result`), `discipline` (synchronised is
  `TRA`), `label`, `value` (the place in the last round reached), `caption`, `event`, `text` (the start of the caption) and, only in pairs,
  `partner` (`id`, `first`, `last`, `country`, `gender`). `score`, `score_caption` and `first` (`place` or `score`, what to show first)
  are there only in individual events, when the score is one complete routine.

### `site/data/feats.json`

Feats that are not scores, for `/feats`: `{"coverage", "estimated", "facts", "groups", "drawn", "jumps"}`.

- `facts`: `{"id", "group", "disciplines", "gender", "title", "text", "detail", "source": {"name", "url"}}`. `disciplines` holds `TRA`, `SYN`,
  `DMT`, `TUM` or `all`; `gender` is `Women`, `Men`, `both`, `Mixed` or empty; `url` is missing when we counted it in our database;
  `estimated` is only there when it is `true`.
- `groups`: the questions of the complete list, in order.
- `drawn`: the feats with a drawing, in order. `drawing` says which one, and the numbers it needs come with it.
- `jumps`: discipline → `[{"id", "big"}]`, the feats shown one jump at a time, with the number written large.

### `site/data/body_facts.json`

The body in the air, told with comparisons, the first part of `/feats`: `{"coverage", "estimated", "panels", "heights", "gravity", "bed",
"contact", "speed_limit", "loads", "race", "spin", "ages"}`. Metres, seconds and km/h.

- `panels`, in order: `{"id", "title", "text", "hint", "detail": [paragraphs], "sources": [{"name", "url"}]}`. `hint` is only in some. The
  panel `height` has no title or text of its own: they are in `heights`.
- `heights`: whose jump it is, one for each button: `{"button", "title", "beside", "text", "woman", "air", "rise", "feet", "speed"}`. `air` is
  the average time of flight of one jump; `rise` (above the bed), `feet` (above the floor) and `speed` are estimates worked out from it.
- `loads`: `{"name", "g"}`; `more` is only there, `true`, when the real number is higher than `g`.
- `race`: seconds of the ten jumps (`gymnast`) and of the 200 metres (`runner`). `spin`: turns a minute of the `gymnast` and of the `vinyl`.
- `ages`: `{"id", "age", "name"}`, from the youngest to the oldest.

### `site/data/calendar.json`

The competitions to come and every season since 1964, for `/calendar`. Written by `stats/calendar.py`: `{"coverage", "estimated",
"to_come", "seasons"}`.

- `to_come`, by date: `{"event_id", "start", "end", "name", "city", "country", "disciplines", "olympic_qualifier", "confirmed"}`.
  `confirmed` is false while World Gymnastics has not approved the competition.
- `seasons`, the newest first: `{"year", "groups"}`. A group: `name` (`Seniors`, `Juniors`, `Age groups`; a competition with several levels is
  in the first) and `competitions`: `{"event_id", "start", "end", "name", "city", "country", "disciplines", "levels", "athletes", "smaller"}`.
  `event_id` is the number at World Gymnastics, null when it has none; `country` is null when the source does not say it; `athletes` counts
  the ones in our data; `smaller` is true for a competition that is not major.

### `site/data/about_data.json`

How much data there is, for `/data`, written into the page when the site is built. Written by `stats/about_data.py`: `athletes`,
`athletes_with_results`, `competitions`, `competitions_by_level` (name of the group → number), `competitions_with_totals_only`, `first_year`,
`last_year`, `routines`, `routines_that_add_up` (the marks give the printed total), `historic_places`, `historic_places_confirmed` (official or
in two sources) and `routines_by_kind`: `{"name", "routines", "from", "to"}`, in the order of `database/rules/about_data.json`.

### `site/data/vision.json`

The numbers of `/vision/in-writing`, written into the page when the site is built. Written by `stats/vision.py`: `worlds` → `first` and
`latest`: `{"year", "city", "athletes", "countries"}` of the individual trampoline, women and men together; `season`: `{"year",
"competitions", "countries"}`, the major senior competitions of the last season that is over; `after_games`: `{"year", "city",
"athletes", "back", "worlds_year", "worlds_city", "at_worlds"}`, the athletes of the last Olympic Games, how many have competed again as
seniors and how many were at the next World Championships; `parks`: `{"first_year", "first_parks", "latest_year", "latest_parks",
"jumpers_in_millions"}` and `training`: `{"hours_on_trampoline"}`, from outside sources written in `database/rules/vision.json`;
`rule_changes`: `[{"year", "short"}]`, the changes of the mark or of the format of individual trampoline since 2001; `triples`:
`[{"year", "triples"}]`, the most triple somersaults in one routine of men; `weeks`: `{"year", "weeks", "with_competition"}`, the weeks of
the last season (0 is the first one of January) when the Olympic Games, the Worlds, the Europeans or a World Cup started; `series`:
`{"year", "major_reason", "some_part"}`, % of the Formula 1 fans of a survey who follow it because of a series; `club_league`: `{"since",
"year", "clubs"}`, the club league of Germany; `games`: `[{"year", "athletes"}]`, individual trampoline at each Olympic Games, the last one
being the places of the next Games; `finalists`: `{"worlds_year", "games_year", "games_city", "finalists", "absent"}`, the individual
finalists of the last Worlds before the last Games, and how many were not at those Games.

### `site/data/open_questions.json`

What we ask the community, for `/questions`. Written by `stats/open_questions.py`: `{"coverage", "estimated", "two_names", "without_results",
"totals_only", "gaps", "solved"}`. Every open question has an `id`, unique in the file: the server only accepts answers to these.

- `two_names`: `{"id", "competition", "event", "question", "sides"}`. Two `sides`: `answer`, `small` and `big` (the name as it is drawn, `big`
  is a list of lines), `says` (who gives this version) and `source` (address).
- `without_results` and `totals_only`, by date: `{"id", "name", "city", "country", "year"}`. `id` is the `event_id`.
- `gaps`: `{"id", "question", "text"}`.
- `solved`: `{"id", "question", "answer", "thanks"}`. `thanks` is empty when the person did not ask to be named.
