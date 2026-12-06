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
git push -q origin main >/dev/null 2>&1; check "push to main is refused" $? 1
git checkout -qb feat/x; sed -i.bak 's/"ws-acme"\]/"ws-globex"]/' src/invoices.ts && rm src/invoices.ts.bak; git commit -qam red
git push -q origin feat/x >/dev/null 2>&1; check "push with failing tests is refused" $? 1
git revert --no-edit HEAD >/dev/null
git push -q origin feat/x >/dev/null 2>&1; check "push with passing tests is allowed" $? 0
git push -q origin --delete feat/x >/dev/null 2>&1; check "branch deletion skips tests" $? 0
exit $fail
