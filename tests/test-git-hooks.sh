#!/usr/bin/env bash
# Regression check for the layer B git hooks, run against a scratch copy of examples/sample-app.
set -uo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
cp -R "$src/examples/sample-app" "$t/app"; git init -q --bare "$t/remote.git"
cd "$t/app" && git init -q -b main && git remote add origin "$t/remote.git"
bash "$src/skills/throughline-workflow/scripts/init-project.sh" >/dev/null
git add -A && git commit -qm init
fail=0
check() { if [[ "$2" == "$3" ]]; then echo "ok   $1"; else echo "FAIL $1 (exit $2, want $3)"; fail=1; fi; }

echo 'AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY' > src/creds.ts; git add src/creds.ts
git commit -qm s >/dev/null 2>&1; check "commit with a secret is refused" $? 1; git reset -q HEAD src/creds.ts; rm src/creds.ts
echo 'X=1' > .env; git add -f .env
git commit -qm e >/dev/null 2>&1; check "commit of .env is refused" $? 1; git reset -q HEAD .env; rm .env
echo 'export const k = process.env.API_KEY_FOR_PAYMENTS;' > src/key.ts; git add src/key.ts
git commit -qm k >/dev/null 2>&1; check "commit of an env reference is allowed" $? 0
git log --oneline | grep -q "chore: set up throughline"; check "init-project makes the first commit in a new repo" $? 0
git push -q origin main >/dev/null 2>&1; check "first push of main to an empty remote is allowed" $? 0
git commit -q --allow-empty -m "chore: direct change"
git push -q origin main >/dev/null 2>&1; check "push to main is refused once it exists" $? 1
git reset -q --hard HEAD~1
git checkout -qb feat/x; sed -i.bak 's/"ws-acme"\]/"ws-globex"]/' src/invoices.ts && rm src/invoices.ts.bak; git commit -qam red
git push -q origin feat/x >/dev/null 2>&1; check "push with failing tests is refused" $? 1
git revert --no-edit HEAD >/dev/null
git push -q origin feat/x >/dev/null 2>&1; check "push with passing tests is allowed" $? 0
git push -q origin --delete feat/x >/dev/null 2>&1; check "branch deletion skips tests" $? 0

printf 'git:\n  branch: "^(feat|fix)/[a-z0-9-]+$"\n  commits: conventional\n' >> .throughline/config.yml
git add -A; git commit -qm "add git rules" >/dev/null 2>&1; check "non-conventional message is refused" $? 1
git commit -qm "chore(config): add git rules" >/dev/null 2>&1; check "conventional message is allowed" $? 0
git commit -q --allow-empty -m "feat!: breaking change (T2)" >/dev/null 2>&1; check "breaking-change marker is allowed" $? 0
git checkout -qb wip/y; git push -q origin wip/y >/dev/null 2>&1; check "push of a branch off git.branch is refused" $? 1
git branch -qm feat/y; git push -q origin feat/y >/dev/null 2>&1; check "push of a branch matching git.branch is allowed" $? 0
git init -q --bare "$t/empty2.git"; git push -q "$t/empty2.git" main >/dev/null 2>&1
check "first push of main to an empty remote is allowed under git.branch" $? 0

sed -i.bak 's/lint: none/lint: "echo lint broke; exit 1"/' .throughline/config.yml && rm .throughline/config.yml.bak
printf 'guardrails:\n  pre_push: [test, lint]\n' >> .throughline/config.yml
git checkout -qb feat/z; git commit -qam "chore: run lint before push"
git push -q origin feat/z >/dev/null 2>&1; check "push with failing lint is refused" $? 1
sed -i.bak 's/lint: "echo lint broke; exit 1"/lint: "true"/' .throughline/config.yml && rm .throughline/config.yml.bak
git commit -qam "chore: fix lint"; git push -q origin feat/z >/dev/null 2>&1; check "push with passing test and lint is allowed" $? 0

# W5: the document templates (DESIGN.md tokens, SPEC, BRIEF, ADR) must not look like secrets to pre-commit.
mkdir -p docs/templates && cp "$src"/skills/*/references/*-TEMPLATE.md docs/templates/ && git add docs/templates
git commit -qm "docs: add templates" >/dev/null 2>&1; check "document templates pass the secret scan" $? 0
exit $fail
