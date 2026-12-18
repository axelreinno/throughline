---
name: throughline-ship
description: Take a finished branch to production - PR with evidence and risk, CI green, merge, deploy, smoke check, rollback ready. Use when PLAN.md has Status reviewed, or the user says "ship it", "open a PR", "merge", "deploy", "rilis", "naikkan ke production". Last stage of throughline.
---

# Ship

**Iron law: ask the user before merge and before production deploy, every time** (unless project config says `Auto-merge allowed: yes`).

## Interface

- Reads: the branch; `PLAN.md` Verify and Review sections; `.throughline/config.yml` for PR tool, deploy, smoke check, rollback. Missing config → ask once, offer to save it.
- Writes: PR, `## Ship` in PLAN.md.
- Hooks: `before-ship` extensions run before pre-flight; `after-ship` extensions run after the smoke check passes. Optional hooks run too; one that is skipped or fails gets a line in `## Log` ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Sets: `Status: shipped` in PLAN.md and SPEC.md.
- Requires `## Verify`, `## Review` (Micro: the self-check), and a `## Ext: <name>` result for every required `after-verify` and `after-review` hook in PLAN.md. Missing → stop and load that stage first. Never open a PR on unverified code.

## 1. Pre-flight

- Each `before-ship` extension in `extensions:` has run (optional ones too) and left its result or a `## Log` line.
- The work is on its own branch, not the default branch (work committed straight on it: stop and tell the user). Up to date with the default branch, by `git.update` (default `merge`; `rebase` on a pushed branch needs `--force-with-lease`, which asks the user); tests green after the update.
- Branch name and every commit message (and the squash title) follow `git:` in the config.
- Diff free of secrets, debug code, stray files (`git diff --stat <default>...HEAD`).
- Migrations backward compatible with production.
- `python3 <scripts>/adr-check.py` (located as in `throughline-review`) lists no trigger without an `Accepted` ADR.
- `python3 <scripts>/status.py --check --slug <slug>` reports no missing hook and no contradiction.
- Rollback known and written down.
- The smoke check has run against this branch's build or preview, when it can reach one. A check that reads markup, text or routes the change touches is fixed now, not found red after the merge. A preview behind a login (Vercel Authentication and the like) is reached with the host's own bypass the user already has (`vercel curl`, a protection-bypass token they give), never by turning the protection off; ask for it before the PR, not after.
- A change the user sees (a new look, new pages): the user has looked at the build on their own screen and said it is right, before the PR. Serve the production build locally (with the LAN address for a phone) and name what shows only once (a first-visit intro: use a private window) and what to scroll through. Their findings go back through implement and verify.

## 2. PR

A new remote with no branches yet first gets the default branch: `git push -u origin <default_branch>` (the guardrails allow, and ask for, only this first push; never create it through the host's API). Report a step as done only from its command output. Push the branch (the pre-push hook checks its name and runs `guardrails.pre_push`) and open the PR (`gh pr create` / `glab mr create`). With `pr: none` there is no PR: push the branch if a remote exists and merge locally in step 4. PR body:

```markdown
## What
<1–3 lines; link to docs/throughline/<slug>/SPEC.md if any>

## Evidence
<test counts, eval score, screenshots for UI>

## Risk
- Door: one-way | two-way
- Blast radius: <who is affected if it breaks>
- Rollback: <command/procedure>

## Deferred
<Should findings deferred and open Nits from ## Review; omit when empty>
```

With `ship.merge: squash` the PR title becomes the commit message, so it follows `git.commits`.

## 3. CI

Watch until done. Failure → read the log, reproduce locally, fix, push (load `throughline-debug` when the cause is not obvious). Re-run only for a proven infrastructure flake, and say so.

## 4. Record, then merge

Documents merge with the code, and a protected default branch takes no follow-up commit, so the record is the branch's last commit before the merge:

```markdown
## Ship (<date>)
- PR: <url or "none (pr: none)">, merge: <ship.merge>
- Deploy: <how, or none> · Smoke: <check> · Rollback: <command>
- Smoke before merge: <result, or "not reachable: <why>"; then live proof comes only after the merge>
```

Make this commit only once step 3 is green, deploy previews and other required checks included; while any is red or pending, PLAN.md stays `reviewed`. Set `Status: shipped` in PLAN.md and SPEC.md in that commit; the new commit's checks must be green again before the merge. The record is part of getting ready to merge, so it is pushed before you ask: the user may merge on the host themselves the moment they say yes. Never call the PR ready while this commit is missing; if you stop before it (the user asked you to), say plainly that a merge now leaves the record out, and that it then goes in a small docs PR after the merge. Show CI status, review state, risk block, and whether the smoke check has run against the change or waits for production; ask. Merge with `ship.merge` (`squash` by default, `merge` or `rebase`). With `pr: none` and a protected default branch, stop after the local merge: pushing it is the user's step (the guardrails refuse it); say so.

## 5. Deploy

- Auto-deploy on merge → watch that run to completion.
- Manual command → ask, then run.
- Mobile → build and submit to the configured beta track; the store release is the user's call.
- AI app → if prompts/models changed, confirm evals on the deployed config.

## 6. Smoke check

Run it against production; scan logs/error tracker for new errors. A check that fails within the first minutes after a deploy may be retried a few times over about two minutes (edge propagation); still failing, or failing after that, is a failure. Failure → tell the user now, propose rollback, run it on their go.

## 7. Close

Smoke check passed → run the `after-ship` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order. Then report the merge sha, the deploy run, and the smoke result to the user (and on the PR). A failed smoke check after merge is a rollback plus a new bugfix, not an edit of the merged record; on an unprotected default branch the results may go into `## Ship` in a follow-up commit. Remove the local branch/worktree.

## Red flags

Merging on yellow CI · `Status: shipped` with an empty `## Ship` or before checks are green · pushing a protected default branch · re-running red jobs until green · deploying without a rollback · "deployed" without a smoke check · a smoke check first run against the change after the merge without the record saying so · asking to merge while the record commit is not pushed.
