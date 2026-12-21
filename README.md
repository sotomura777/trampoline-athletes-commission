# Trampoline Athletes' Commission

Website of the Trampoline Athletes' Commission (trampoline, double mini-trampoline and tumbling).
An independent project by the athletes, for the athletes.

## What is here

| Folder | Content |
|---|---|
| `site/` | The site that gets published. Plain HTML, CSS and JavaScript: no build step on the host. |
| `site/assets/` | Styles, scripts, images, fonts (self-hosted) and logo. |
| `site/data/athletes.js` | The athletes and results the pages read. Built from the database. |
| `site/assets/img/athletes/` | Athlete photos, cut out and printed in two inks by `tools/photos/build.py` from the list in `database/sources/photos.csv` (author and licence of each one). |
| `site/_headers` | Security and cache rules applied by Cloudflare. |
| `database/` | The data: source CSV files, the corrections list, the rule changes and the script that builds the SQLite database. |
| `assets/logo/` | The logo in SVG (main, one line, stacked and symbol; colour and white). |
| `worker/` | The server for predictions and contributions (`/api/*`). |
| `tests/`, `tools/check.py` | The checks, also run by GitHub on every pull request. |
| `docs/` | How the project is built (`architecture.md`) and the shape of the data (`data-contract.md`). |
| `tools/` | `split_site.py`, which turns the single-file prototype into the organised site, the checks and the font sources. |

## Working on it

```bash
# see the site locally
python3 -m http.server --directory site 8000      # then open http://localhost:8000

# rebuild the database after changing a CSV or adding a correction
pip install -r requirements-dev.txt
python3 database/build_db.py                       # writes database/trampoline.sqlite (not committed)

# regenerate site/ from a new single-file prototype
pip install fonttools brotli
python3 tools/split_site.py path/to/prototype.html
```

To fix a wrong value, add one line to `database/corrections.csv` (date, table, condition, column, new value, reason) and rebuild. Never edit the database by hand.

## Rules of this repository

- No secrets in the code: keys and passwords live only in GitHub and Cloudflare secrets.
- Proposals sent through the site are never stored in this repository.
- Statistics come from official sources (World Gymnastics, European Gymnastics result books, FIG Codes of Points) and are always shown by discipline, women and men apart, seniors apart from juniors and age groups.
- Athlete data is limited to name, country, year of birth and results, with a link to the official profile. No biography text is copied.

## Security

- No inline scripts: the Content Security Policy in `site/_headers` only allows scripts, fonts and data from the site itself.
- No third-party requests: fonts are served from `site/assets/fonts/` (SIL Open Font License, licences next to the files).
- The site cannot be embedded in other pages (`frame-ancestors 'none'`).

## Not done yet

- The proposal form is not connected: it tells the visitor that nothing was sent. The server exists (`worker/`); the form still has to use it.
- The pages are still generated from the prototype and then split; the generator is not in this repository yet. The steps are in `docs/architecture.md`.
- Automatic data updates (GitHub Actions) are not set up.

## Hosting

Static site on Cloudflare (Workers static assets), configured in `wrangler.jsonc`. Build command: none. Deploy command: `npx wrangler deploy`. The published folder is `site`.
