#!/usr/bin/env bash
# Restore examples/sample-app to its committed state after an experiment.
# Touches only this folder: tracked changes are reverted, untracked files removed.
set -euo pipefail
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
git -C "$dir" restore --source=HEAD --staged --worktree -- .
git -C "$dir" clean -fdq -- .
echo "sample-app reset to HEAD"
