---
name: throughline-implement
description: Implement a plan or a well-defined change with strict test-driven development, one commit per task, on a feature branch. Use when PLAN.md has Status plan-approved or implementing, or the user says "implement", "start coding", "lanjut task berikutnya", "kerjakan". Works alone; uses debug and verify when installed.
---

# Implement

**Iron law: no production code without a failing test first.** Watch it fail for the right reason, then make it pass.

## Interface

- Reads: `docs/throughline/<slug>/PLAN.md`. If there is none: write a numbered task list for the request in chat (each with its test), confirm it with the user, and work from that.
- Writes: commits on `feat/<slug>`; ticks tasks in PLAN.md when it exists.
- Sets: `Status: implementing`, then `implemented`.
- Next: `throughline-verify` if installed; otherwise run the full suite, lint, and build yourself and show the output before saying done.

## 1. Set up

- Create or switch to the feature branch from an up-to-date default branch. Use a worktree if supported and other work is in progress.
- Run the full test suite once and record the baseline. Red baseline → stop and tell the user; it hides your regressions.

## 2. Per task, in order

1. **Red**: write the test. Run it. It fails on an assertion, not an import error. Passing already → the test is wrong.
2. **Green**: minimum code to pass. Reuse existing helpers and patterns.
3. **Refactor**: only what this task touched. Stay green.
4. **Check**: the task's test → the touched area's tests → lint/typecheck.
5. **Commit**: one per task, conventional message referencing the task (`feat: ... (T3)`), checkbox ticked in the same commit.

Red step by stack:
- **Web**: test at the user-visible level (rendered text, roles).
- **Backend**: HTTP-level test against a real test DB if the project has one; include 401/403/404 paths.
- **Mobile**: widget/unit tests for logic; mark device-only checks for verification.
- **AI app**: add eval cases for the behaviour; parsing, tool routing, and guards get unit tests.

## 3. When stuck

- Cause not obvious after one look → `throughline-debug` if installed; otherwise reproduce, find the root cause, then fix. No guess-and-retry.
- Plan or spec is wrong → stop, explain, propose the change, wait for the user. Never silently diverge.
- Same task fails 3 times → stop and report with evidence.

## 4. Gate

All tasks done, full suite green against baseline, lint/typecheck clean. Set `Status: implemented`.

## Delegation

With subagent support and independent tasks, give each task to a fresh subagent with the task, SPEC.md, PLAN.md, and this TDD loop. Read every returned diff before ticking it: a subagent's "done" is a claim.

## Red flags

Code before test · "I'll add tests after" · a test that never failed · several tasks in one commit · editing tests to make them pass.
