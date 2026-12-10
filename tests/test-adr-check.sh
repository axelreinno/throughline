#!/usr/bin/env bash
# Regression check for skills/throughline-workflow/scripts/adr-check.py on a scratch copy of sample-app.
set -uo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
check="python3 $src/skills/throughline-workflow/scripts/adr-check.py"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
cp -R "$src/examples/sample-app" "$t/app"; cd "$t/app" && git init -q -b main && git add -A && git commit -qm init
fail=0
expect() { if grep -q -- "$2" <<< "$3"; then echo "ok   $1"; else echo "FAIL $1"; echo "$3" | sed 's/^/     /'; fail=1; fi; }

git checkout -qb feat/x
expect "clean branch fires nothing" "no ADR triggers" "$($check)"
echo "export const x = 1;" > src/util.ts; git add -A; git commit -qm util
expect "plain code change fires nothing" "no ADR triggers" "$($check)"
python3 - <<'P'
import json; p=json.load(open("package.json")); p["dependencies"]={"pg":"^8.11.0","openai":"^4.0.0"}; json.dump(p,open("package.json","w"),indent=2)
P
git commit -qam deps
out=$($check)
expect "new dependency fires dependency" "dependency: package.json" "$out"
expect "pg fires datastore" "datastore: package.json (pg)" "$out"
expect "openai fires llm-provider" "llm-provider: package.json (openai)" "$out"
mkdir -p db/migrations && echo "ALTER TABLE invoices DROP COLUMN customer;" > db/migrations/002_drop.sql
expect "uncommitted migration fires breaking-migration" "breaking-migration: db/migrations/002_drop.sql" "$($check)"
mkdir -p src/auth && echo "export {};" > src/auth/session.ts && echo "FROM node:24" > Dockerfile
out=$($check)
expect "auth folder fires auth" "auth: src/auth/session.ts" "$out"
expect "Dockerfile fires infra" "infra: Dockerfile" "$out"

# E1-10: a new repo whose first commits are on a feature branch has no main; that must not read as "no triggers".
g="$t/greenfield"; mkdir "$g" && cd "$g" && git init -q -b main && git checkout -qb feat/site
echo '{"dependencies":{"astro":"^7.0.0"}}' > package.json && echo "x" > bun.lock && git add -A && git commit -qm init
out=$($check)
expect "missing base is said, not silent" "base main not found" "$out"
expect "missing base: package.json fires dependency" "dependency: package.json" "$out"
expect "missing base: bun.lock fires dependency" "dependency: bun.lock" "$out"
exit $fail
