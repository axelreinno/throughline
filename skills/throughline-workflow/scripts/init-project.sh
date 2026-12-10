#!/usr/bin/env bash
# Set up throughline guardrails in the current git repository:
#   .throughline/git-hooks/  shared pre-commit, commit-msg and pre-push hooks (commit this folder)
#   core.hooksPath           points git at them (each teammate runs this script once)
#   docs/adr/                ADR folder (or adr.dir from the config)
#   AGENTS.md                a short block that sends other agents to the router
# .throughline/config.yml is written by the agent on first use (it detects your commands);
# the annotated template is ../references/config.yml.
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git rev-parse --show-toplevel)"

mkdir -p "$root/.throughline/git-hooks"
cp "$src/git-hooks/pre-commit" "$src/git-hooks/commit-msg" "$src/git-hooks/pre-push" "$src/tl_config.py" "$root/.throughline/git-hooks/"
chmod +x "$root/.throughline/git-hooks/pre-commit" "$root/.throughline/git-hooks/commit-msg" "$root/.throughline/git-hooks/pre-push"
git -C "$root" config core.hooksPath .throughline/git-hooks

adr_dir=$(cd "$root" && python3 "$src/tl_config.py" get adr.dir docs/adr 2>/dev/null || echo docs/adr)
mkdir -p "$root/$adr_dir"
[[ -n "$(ls -A "$root/$adr_dir")" ]] || touch "$root/$adr_dir/.gitkeep"

# Agents without a SessionStart hook (Codex, Cursor, Gemini CLI...) read AGENTS.md: point them at the router.
grep -q "<!-- throughline -->" "$root/AGENTS.md" 2>/dev/null || cat >> "$root/AGENTS.md" <<'EOF'

<!-- throughline -->
## Throughline

For any request that changes code (feature, bugfix, hotfix, refactor, release), load the `throughline-workflow` skill first and follow it; it names the stage skill (`throughline-*`) to load next. Project settings: `.throughline/config.yml`. Work state: `docs/throughline/<slug>/`. Decisions: `docs/adr/`.
<!-- /throughline -->
EOF

echo "throughline: hooks installed in .throughline/git-hooks (core.hooksPath set), ADR folder $adr_dir, AGENTS.md pointer"

# A repository without commits gets one on its current (default) branch, so feature branches have a base,
# and a PR has a target once the default branch is pushed.
if ! git -C "$root" rev-parse --verify --quiet HEAD >/dev/null; then
  git -C "$root" add .throughline/git-hooks "$adr_dir" AGENTS.md
  if git -C "$root" commit -q -m "chore: set up throughline"; then
    echo "throughline: new repository; first commit made on $(git -C "$root" symbolic-ref --short HEAD)"
  else
    echo "throughline: could not make the first commit (git user.name/email set?); commit .throughline, $adr_dir and AGENTS.md yourself"
  fi
fi
[[ -f "$root/.throughline/config.yml" ]] || echo "throughline: no .throughline/config.yml yet; your agent creates it on first use"
