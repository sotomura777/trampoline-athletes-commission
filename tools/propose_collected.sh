#!/usr/bin/env bash
# Looks for new entry lists and results and opens one pull request per competition, for the owner to approve.
# Run by .github/workflows/collect.yml from a clean copy of main. It never touches main.
set -euo pipefail

collector=database/sources/entries/collect.py
report="$(mktemp)"

propose() {
  local event="$1" branch="collect/$1" title body number
  title="$(sed -n 's/^## //p' "$report" | head -1)"
  body="$(mktemp)"
  {
    echo "Collected from the official pages. Merging publishes it on the site."
    echo
    cat "$report"
    [ "$2" = ok ] || echo "- ⚠ The tests failed with this data. Do not merge before a person looks at it."
  } > "$body"
  git checkout -q -B "$branch"
  git add database/sources site worker
  git commit -q -m "Collect: $title"
  git push -q --force origin "$branch"   # only this robot writes in collect/*
  number="$(gh pr list --head "$branch" --state open --json number --jq '.[0].number')"
  if [ -n "$number" ]; then
    gh pr edit "$number" --body-file "$body"
  elif ! gh pr create --head "$branch" --base main --title "Collect: $title" --body-file "$body"; then
    # The repository does not let the robot open pull requests: leave a note with the link instead.
    echo "Open the pull request: $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/compare/main...$branch?expand=1" >> "$body"
    number="$(gh issue list --state open --search "\"Collect: $title\" in:title" --json number --jq '.[0].number')"
    [ -n "$number" ] || gh issue create --title "Collect: $title" --body-file "$body"
  fi
}

for event in $(python3 "$collector" --list); do
  git checkout -q --detach origin/main
  git clean -fdq database/sources site
  python3 "$collector" --event "$event" --report "$report"
  if [ ! -s "$report" ]; then
    git checkout -q -- .
    continue
  fi
  state=ok
  { python3 generator/build_site.py && python3 -m pytest -q tests && python3 tools/check.py; } || state=failed
  propose "$event" "$state"
done
