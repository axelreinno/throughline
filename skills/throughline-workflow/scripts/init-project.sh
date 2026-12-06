#!/usr/bin/env bash
# Set up throughline guardrails in the current git repository:
#   .throughline/git-hooks/  shared pre-commit and pre-push hooks (commit this folder)
#   core.hooksPath           points git at them (each teammate runs this script once)
#   docs/adr/                ADR folder (or adr.dir from the config)
# .throughline/config.yml is written by the agent on first use (it detects your commands);
# the annotated template is ../references/config.yml.
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git rev-parse --show-toplevel)"

mkdir -p "$root/.throughline/git-hooks"
cp "$src/git-hooks/pre-commit" "$src/git-hooks/pre-push" "$src/tl_config.py" "$root/.throughline/git-hooks/"
chmod +x "$root/.throughline/git-hooks/pre-commit" "$root/.throughline/git-hooks/pre-push"
git -C "$root" config core.hooksPath .throughline/git-hooks

adr_dir=$(cd "$root" && python3 "$src/tl_config.py" get adr.dir docs/adr 2>/dev/null || echo docs/adr)
mkdir -p "$root/$adr_dir"
[[ -n "$(ls -A "$root/$adr_dir")" ]] || touch "$root/$adr_dir/.gitkeep"

echo "throughline: hooks installed in .throughline/git-hooks (core.hooksPath set), ADR folder $adr_dir"
[[ -f "$root/.throughline/config.yml" ]] || echo "throughline: no .throughline/config.yml yet; your agent creates it on first use"
