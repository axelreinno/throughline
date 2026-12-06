#!/usr/bin/env bash
# Install throughline skills for coding agents.
#
#   bash scripts/install.sh                 # all agents, user-level (~)
#   bash scripts/install.sh claude          # only Claude Code
#   bash scripts/install.sh agents gemini   # Codex/OpenCode (.agents) + Gemini CLI
#   PROJECT=1 bash scripts/install.sh       # into ./ instead of ~
#   LINK=1 bash scripts/install.sh          # symlink (stays in sync with this clone)
#   SKILLS="verify debug" bash scripts/install.sh claude   # only some bricks
#
# Targets: claude -> .claude/skills, agents -> .agents/skills (Codex, OpenCode, Cursor...), gemini -> .gemini/skills
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/skills"
base="${HOME}"; [[ "${PROJECT:-}" == 1 ]] && base="$PWD"
targets=("$@"); [[ ${#targets[@]} -eq 0 ]] && targets=(claude agents gemini)

for t in "${targets[@]}"; do
  case "$t" in
    claude|agents|gemini) dest="$base/.$t/skills" ;;
    *) echo "unknown target: $t (use claude, agents, gemini)" >&2; exit 1 ;;
  esac
  mkdir -p "$dest"
  for skill in "$src"/*/; do
    name="$(basename "$skill")"
    [[ -n "${SKILLS:-}" && " $SKILLS " != *" $name "* ]] && continue
    rm -rf "${dest:?}/$name"
    if [[ "${LINK:-}" == 1 ]]; then ln -s "${skill%/}" "$dest/$name"; else cp -R "${skill%/}" "$dest/$name"; fi
  done
  echo "installed ${SKILLS:-all skills} -> $dest"
done
