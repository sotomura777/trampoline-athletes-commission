#!/usr/bin/env bash
# Looks for new entry lists and results and opens one pull request per competition, for the owner to approve.
# Run by .github/workflows/collect.yml from a clean copy of main, with the ids to look at in EVENTS. It never touches main.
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
    if [ "$2" = ok ] && grep -q '^- Official results' "$report"; then python3 tools/medal_links.py "$1"; fi
    # the facts of /feats that these results beat: only a warning, the page changes after the owner's yes
    if [ "$2" = ok ]; then python3 tools/fact_news.py || echo '- ⚠ The facts of /feats could not be compared with these results.'; fi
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

# true when the pull request of this competition already has exactly this data: nothing to build or to tell the owner again
already_proposed() {
  git fetch -q origin "collect/$1" 2>/dev/null || return 1
  git add database/sources
  git diff --cached --quiet FETCH_HEAD -- database/sources
}

for event in $EVENTS; do
  git checkout -q --detach origin/main
  git clean -fdq database/sources site
  python3 "$collector" --event "$event" --report "$report"
  if [ ! -s "$report" ]; then
    git checkout -q -- .
    continue
  fi
  if [ -n "${ONLY_RUNNING:-}" ] && already_proposed "$event"; then
    git reset -q --hard
    continue
  fi
  state=ok
  { python3 generator/build_site.py && python3 -m pytest -q tests && python3 tools/check.py; } || state=failed
  propose "$event" "$state"
done
