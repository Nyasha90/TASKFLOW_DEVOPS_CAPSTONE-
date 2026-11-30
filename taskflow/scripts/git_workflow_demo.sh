#!/usr/bin/env bash
# Phase 1 demo: branches, merge, merge conflict and its resolution - in a throw-away repository.
set -euo pipefail
DIR=$(mktemp -d); cd "$DIR"
git init -q -b main && git config user.email demo@example.com && git config user.name "Demo"

echo "version: 1" > config.txt && git add . && git commit -qm "chore: initial commit"

git checkout -qb feature/priority-engine
echo "version: 2-priority" > config.txt && git commit -qam "feat: smart priority engine"

git checkout -q main && git checkout -qb feature/focus-timer
echo "version: 2-focus" > config.txt && git commit -qam "feat: focus timer"

git checkout -q main
git merge --no-ff -q feature/priority-engine -m "merge: priority engine"
echo ">>> merging a second branch that edited the same line -> conflict expected"
git merge --no-ff feature/focus-timer -m "merge: focus timer" || true
echo "--- conflicted file ---"; cat config.txt
echo "version: 2-priority+focus" > config.txt           # resolve manually
git add config.txt && git commit -qm "merge: focus timer (resolve conflict in config.txt)"
echo "--- history ---"; git log --oneline --graph
echo "demo repo: $DIR"
