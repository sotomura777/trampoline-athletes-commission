#!/usr/bin/env bash
# Brings the official calendar to the site. Run by .github/workflows/calendar.yml from a clean copy of main.
# Any failure stops here, before the push, and the site stays as it was.
set -euo pipefail

calendar=database/data/wg_events/calendar.json
news="$(python3 database/data/wg_events/next_competitions.py)"
if git diff --quiet -- "$calendar"; then
  echo 'Nothing new in the calendar.'
  exit 0
fi

python3 generator/build_site.py
python3 -m pytest -q tests
node --test tests/*.mjs
python3 tools/check.py

git add "$calendar" site worker/contests.json
if ! git diff --quiet; then
  echo 'The build changed files outside the site:'
  git diff --stat
  exit 1
fi
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git commit -q -m 'Official calendar of the coming competitions' -m "$news"
git push -q origin HEAD:main   # refused if someone published in the meantime: the next day tries again
echo "$news"
