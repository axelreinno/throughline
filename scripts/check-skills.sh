#!/usr/bin/env bash
# Check every skills/*/SKILL.md against the contract in AGENTS.md.
set -uo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fail=0
for f in "$root"/skills/*/SKILL.md; do
  dir="$(basename "$(dirname "$f")")"
  err=()
  [[ "$(sed -n 's/^name: //p' "$f" | head -1)" == "$dir" ]] || err+=("name != folder")
  desc="$(sed -n 's/^description: //p' "$f" | head -1)"
  (( ${#desc} > 0 && ${#desc} <= 1024 )) || err+=("description length ${#desc}")
  lines=$(wc -l < "$f" | tr -d ' ')
  (( lines <= 150 )) || err+=("$lines lines > 150")
  grep -q '\*\*Iron law' "$f" || err+=("no Iron law")
  grep -q '^## Interface' "$f" || err+=("no Interface")
  grep -q '^## Red flags' "$f" || err+=("no Red flags")
  if (( ${#err[@]} )); then echo "FAIL $dir: ${err[*]}"; fail=1; else echo "ok   $dir ($lines lines)"; fi
done
exit $fail
