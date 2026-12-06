---
name: throughline-ship
description: Take a finished branch to production - PR with evidence and risk, CI green, merge, deploy, smoke check, rollback ready. Use when PLAN.md has Status reviewed, or the user says "ship it", "open a PR", "merge", "deploy", "rilis", "naikkan ke production". Works alone.
---

# Ship

**Iron law: ask the user before merge and before production deploy, every time** (unless project config says `Auto-merge allowed: yes`).

## Interface

- Reads: the branch; `PLAN.md` Verify/Review sections when present; `## spec2ship` in `AGENTS.md` / `CLAUDE.md` for PR tool, deploy, smoke check, rollback. Missing config → ask once, offer to save it.
- Writes: PR, `## Ship` in PLAN.md when it exists.
- Sets: `Status: shipped` in PLAN.md and SPEC.md.
- Without verify/review evidence: run the test suite, lint, and build now and put the output in the PR. Never open a PR on unverified code.

## 1. Pre-flight

- Up to date with the default branch; tests green after the update.
- Diff free of secrets, debug code, stray files (`git diff --stat <default>...HEAD`).
- Migrations backward compatible with production.
- Rollback known and written down.

## 2. PR

Push and open (`gh pr create` / `glab mr create`):

```markdown
## What
<1–3 lines; link to docs/specs/<slug>/SPEC.md if any>

## Evidence
<test counts, eval score, screenshots for UI>

## Risk
- Door: one-way | two-way
- Blast radius: <who is affected if it breaks>
- Rollback: <command/procedure>
```

## 3. CI

Watch until done. Failure → read the log, reproduce locally, fix, push (`debug` if installed). Re-run only for a proven infrastructure flake, and say so.

## 4. Merge

Show CI status, review state, risk block; ask. Merge per project convention (squash by default).

## 5. Deploy

- Auto-deploy on merge → watch that run to completion.
- Manual command → ask, then run.
- Mobile → build and submit to the configured beta track; the store release is the user's call.
- AI app → if prompts/models changed, confirm evals on the deployed config.

## 6. Smoke check

Run it against production; scan logs/error tracker for new errors. Failure → tell the user now, propose rollback, run it on their go.

## 7. Record

```markdown
## Ship (<date>)
- PR: <url>, merged <sha>
- Deploy: <how, run url>
- Smoke: <check> → ok
```

Set `Status: shipped`. Remove the local branch/worktree. Give the user the PR link.

## Red flags

Merging on yellow CI · re-running red jobs until green · deploying without a rollback · "deployed" without a smoke check.
