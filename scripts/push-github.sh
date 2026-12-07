#!/usr/bin/env bash
# Commit everything in this folder and push to github.com/donald-stolz/ai570-narrative-flow-gnn.
# The git directory lives outside the folder because /home/don/PSU is itself a git repo.
# Usage: scripts/push-github.sh ["commit message"]
set -euo pipefail
cd "$(dirname "$0")/.."
export GIT_DIR="$HOME/git/ai570-narrative-flow-gnn.git" GIT_WORK_TREE="$PWD"
git pull --rebase --autostash
git add -A
git diff --cached --quiet || git commit -m "${1:-Update final project}"
git push
