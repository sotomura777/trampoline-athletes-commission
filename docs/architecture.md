# Architecture: how it is today, where it is going

Measured on 21 December 2026. `CLAUDE.md` has the rules; this page has the reasons and the order of the work.
Update it when a step is finished.

## Today

| Fact | Measured |
|---|---|
| Any page of `index.html`, on a mid-range phone with a slow mobile connection | 792 KB downloaded, usable after about 5 seconds |
| `/eras`, which is a page of its own | 467 KB, usable after about 1.5 seconds |
| `index.html` | 1 MB and 17,000 elements: all the pages of the site in one file |
| `site/data/athletes.js` | 1.6 MB: every athlete, downloaded by every page |
| `database/build_db.py` | Builds everything in under 4 seconds, but it is one script with sources, rules and statistics together |

Phone figures: Playwright, Pixel 7 profile, 1.6 Mbit/s, 150 ms latency, processor slowed 4 times.

What holds growth back, most serious first:

1. **The generator of the site is not in this repository.** It is 20 scripts in the project folder (`prototype/`), chained with
   `exec` and joined by replacing text. It also read files from `/tmp`: `stats/rows.json` was already gone (rebuilt on 21/12 from the
   Europeans CSV into `prototype/tmp-deps/stats/`) and the lighter photo of the member card existed only inside the published page
   (saved as `prototype/tmp-deps/site/duo-light.webp`). With those two back, the full chain runs in 6 seconds and gives the published
   page, except for the fixes of pull request 1, which were not published yet.
2. **One page and one data file for everything.** The result books being collected have about 17 MB of exercises. Through
   `athletes.js` they would make every page unusable on a phone.
3. **Rules written inside code, some twice.** Points and importance of competitions are in `site_home.py`, `site_race.py` and
   `site_olympic.py`. The periods used by the records are written in `build_db.py` (trampoline 2009-2012 / 2013-2016) and those of the
   Eras page in `database/rules/eras.csv` (2000-2010 / 2011-2016), so a visitor finds two divisions of the same years. The owner has to
   say whether the records follow the named eras.
4. **Two lists of competitions.** `competitions` has no `event_id` and `event_results` has one, so they are joined by name.
   A pair is stored as `"123|456"` in one cell, which cannot be joined or indexed.
5. **Styles and scripts keep the same name after a change** and browsers hold them for 10 minutes, so a visitor can get the new page
   with the old style. Images are held for a year: a changed image needs a new name.
6. **An address that does not exist answers with the home page** and "200 ok", so search engines may index wrong addresses.
7. **A mistake in the data that is on the site.** The medals of the juniors at the Europeans of 2018 (Baku) and 2021 (Sochi) are stored
   as senior medals, because the source files both under one competition. To fix in the build, with a test that a senior event never has
   two gold medals for different athletes except in a tie.

## How many visitors it takes

Limits of the free plan of Cloudflare, read on 21/12/2026:

| What | Free limit | Meaning here |
|---|---|---|
| Pages, styles, data, images | [no limit on requests](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) | Reading the site does not run out, however many visitors |
| Files | [20,000 per version, 25 MB each](https://developers.cloudflare.com/workers/platform/limits/) | One file per athlete fits (9,420 in the database) |
| Calls to `/api/*` | [100,000 a day](https://developers.cloudflare.com/workers/platform/limits/) | Only predictions, contributions and the inbox use it |
| Rows read by the storage | [5 million a day](https://developers.cloudflare.com/durable-objects/platform/pricing/) | The weak point: the summary of predictions reads every saved prediction each time |
| Rows written by the storage | [100,000 a day](https://developers.cloudflare.com/durable-objects/platform/pricing/) | Enough |

With 10,000 saved predictions in one competition, 500 openings of its summary use up the 5 million. The summary must read running
counts, kept when a prediction is saved.

## Where it is going

```
database/sources/   raw CSV, one folder per source, one file per year when it is big
database/rules/     decisions as data
database/build/     one module per table
stats/              one module per statistic, each writes its own JSON
site/data/          one small JSON per statistic, one per athlete
site/<page>.html    one page per address, with its own script and style
```

Each step leaves the site looking the same, compared by screenshots on a desktop and a phone, and is published by itself.

| Step | What changes | Shared with other work |
|---|---|---|
| 1. Bring the generator here | `generator/` in the repository, no `/tmp`, one command, same page as today. The folder `prototype/` stops being edited | Everyone who edits the prototype: agree on the moment |
| 2. Rules into `database/rules/` | Points, importance, eras, European federations, completion thresholds. Same numbers before and after | Needs the owner's answer about the eras |
| 3. Database in modules | `build/`, `event_id` everywhere, table of members of a pair or team, sources split by year | The research on history and marks, before its data comes in |
| 4. Data by statistic and by athlete | `stats/` and small JSON files; the athlete page first | Athlete photos |
| 5. One page per address | Out of `index.html` one at a time, the heaviest first | Phone and visual work, page by page |
| 6. Hosting details | Names with a version for styles and scripts, a real "not found" page, running counts for predictions | None |
