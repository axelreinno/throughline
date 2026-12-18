---
name: throughline-verify
description: Prove work meets its acceptance criteria with fresh command output before anyone calls it done. Use before claiming anything is complete, fixed, or passing, before commit/PR/merge, when PLAN.md has Status implemented, or when the user asks "is it done", "verify", "cek dulu", "sudah jalan?". Hands off to throughline-review.
---

# Verify

**Iron law: no completion claim without fresh evidence.** If you did not run it in this session, you cannot say it passes.

## Interface

- Reads: acceptance criteria from `docs/throughline/<slug>/SPEC.md`. Missing → stop and load `throughline-write-spec`.
- Writes: `## Verify` in PLAN.md.
- Sets: `Status: verified` (only when the gate holds).
- Next: load `throughline-review` (Micro: `throughline-ship`).
- Hooks: `after-verify` extensions run after the gate, before hand-off ([contract](../throughline-workflow/references/EXTENSIONS.md)).

## 1. Run the checks

Commands from `.throughline/config.yml` if present; else detect from manifests and CI config. Run each fully; read output and exit code.

1. Full test suite
2. Lint and typecheck
3. Production build
4. Stack checks:
   - **Web**: open changed pages in a real browser; each spec'd state (loading, empty, error); no new console errors; keyboard reachable.
   - **Backend**: hit changed endpoints on a running instance; 401 / 404-for-outsider paths; migrations up and down on a scratch DB.
   - **Mobile**: build each platform; run on simulator/emulator; flows marked for device checks; offline path if spec'd.
   - **AI app**: run evals; compare to the spec target and previous run; read every failed case; check latency/cost budget.

A failure that may predate the change is checked on the default branch in a temporary worktree (`git worktree add`, removed afterwards), never by switching the working tree. Stop every process you started for these checks (servers, watchers) before moving on.

## 2. Check criteria one by one

For each criterion: the test or observation that proves it, and its result. A criterion without evidence is not met, even if every test is green. An observation (a screenshot, a page you opened) proves only what no command can check, such as how it looks; behaviour (validation, state changes, responses) needs a test that ran in this session. An AC the user chose to check by hand (logged in PLAN.md) is reported as `manual, by decision of <user>`, never as tested.

## 3. Report

```markdown
## Verify (<date>)
- Tests: <command> → <N passed, 0 failed>
- Lint/typecheck: <command> → clean
- Build: <command> → exit 0
- Stack checks: <what you did and saw>
- AC-1: ✅ <evidence>
- AC-2: ❌ <what is missing>
```

## Gate

All green, all ✅ → run the `after-verify` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order; a failed required hook is a ❌ here. Then `Status: verified`. Micro: also write the self-check of the diff as `## Review` (one line per check) and run the `after-review` hooks before loading `throughline-ship`; a required hook is never skipped because review was. Any ❌ → back to implementation (or `throughline-debug`) with the exact failure.

## Red flags

"should work" · "probably passes" · "looks good" · trusting a subagent's success report · a previous run's output · partial suite runs presented as the full result.
