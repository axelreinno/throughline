---
name: throughline-implement
description: Implement an approved PLAN.md with strict test-driven development, one commit per task, on a feature branch, logging every decision and deviation and stopping for an ADR when a new architectural trigger appears. Use when PLAN.md has Status plan-approved or implementing, or the user says "implement", "start coding", "lanjut task berikutnya", "kerjakan". Hands off to throughline-verify.
---

# Implement

**Iron law: no production code without a failing test first.** Watch it fail for the right reason, then make it pass. A project without a test runner is no exemption: the plan's first task adds one; a plan without one goes back to `throughline-write-plan`.

## Interface

- Reads: `docs/throughline/<slug>/PLAN.md` with `Status: plan-approved` or `implementing`. Missing or not approved → stop and load `throughline-write-plan`.
- Writes: commits on `feat/<slug>`; ticked tasks and `## Log` lines in PLAN.md; SPEC.md changes (approved) when behaviour must change; `Proposed` ADRs.
- Sets: `Status: implementing`, then `implemented`.
- Next: load `throughline-verify`.
- Hooks: `before-implement` extensions run before the first code change ([contract](../throughline-workflow/references/EXTENSIONS.md)).

## 1. Set up

- Create or switch to the feature branch (the `Branch:` in PLAN.md, matching `git.branch`) from an up-to-date default branch. Use a worktree if supported and other work is in progress.
- Take test, lint, and typecheck commands from `.throughline/config.yml` (`commands`).
- Run the `before-implement` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order, before any code change.
- Run the full test suite once and record the baseline in `## Log`. Red baseline → stop and tell the user; it hides your regressions. Continue only if the user accepts the known failures, and log that.

## 2. Per task, in order

1. **Red**: write the test. Run it. It fails on an assertion, not an import error. Passing already → the test is wrong.
2. **Green**: minimum code to pass. Reuse existing helpers and patterns.
3. **Refactor**: only what this task touched. Stay green.
4. **Check**: the task's test → the touched area's tests → lint/typecheck.
5. **Commit**: one per task, message per `git.commits` (default Conventional Commits) referencing the task (`feat(invoices): ... (T3)`), checkbox and any `## Log` line in the same commit.

Red step by stack:
- **Web**: test at the user-visible level (rendered text, roles).
- **Backend**: HTTP-level test against a real test DB if the project has one; include 401/403/404 paths.
- **Mobile**: widget/unit tests for logic; mark device-only checks for verification.
- **AI app**: add eval cases for the behaviour; parsing, tool routing, and guards get unit tests.

## 3. Decisions during work

- **Small deviation** (another approach for the same behaviour, a task split in two): decide, then log one line in `## Log`: `<date> Tn: <what and why> · agent`.
- **Behaviour must change** (an AC is wrong or missing): stop, propose the SPEC.md change, wait for approval, update SPEC.md and log it, then continue. Code never runs ahead of the spec.
- **ADR trigger appears** (a new dependency, datastore or service, breaking migration, public contract change, auth or infra change, new LLM provider or data-writing AI tool, per `adr.triggers`): stop. Write a `Proposed` ADR from [`../throughline-workflow/references/ADR-TEMPLATE.md`](../throughline-workflow/references/ADR-TEMPLATE.md), present it, and wait. On approval mark it `Accepted`, log it, continue. A dev-only package that a tool in an `Accepted` ADR needs to run (its type checker, its test helpers, type definitions) is no new trigger: log it with that ADR's id. Anything the shipped code imports, or a tool the ADRs do not name, is.
- **Conflict with `rules:` or an `Accepted` ADR**: change the approach, or propose a superseding ADR. Never ship the conflict. An ADR that names a tool for a job binds every task doing that job: re-read its Decision before such a task, and doing the job another way (hand-written code instead of the chosen library, the library loaded but unused) is a conflict, not a simplification.

## 4. When stuck

- Cause not obvious after one look → load `throughline-debug`. No guess-and-retry.
- Plan is wrong (task impossible, missing step) → stop, explain, propose the PLAN.md change, wait for the user.
- Same task fails 3 times → stop and report with evidence.

## 5. Gate

All tasks done, full suite green against baseline, lint/typecheck clean, every deviation logged. Set `Status: implemented` and load `throughline-verify`.

## Delegation

With subagent support and independent tasks, give each task to a fresh subagent with the task, SPEC.md, PLAN.md, and this TDD loop. Read every returned diff before ticking it: a subagent's "done" is a claim.

## Red flags

Code before test · "I'll add tests after" · a test that never failed · several tasks in one commit · editing tests to make them pass · a new dependency without an ADR · a deviation that is not in `## Log` · behaviour that differs from SPEC.md · a library an ADR chose for a job, loaded but not doing that job.
