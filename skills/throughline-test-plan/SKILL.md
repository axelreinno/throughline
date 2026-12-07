---
name: throughline-test-plan
description: Throughline extension (hook, after-plan, optional). After the plan is approved, expand every AC into concrete test scenarios - happy path, edges, errors, permissions - each with its level (unit, integration, e2e), its test data, and the task that writes it, so implement and verify work from one list and e2e knows the main flows. Runs when registered under extensions in .throughline/config.yml, or when the user asks for a "test plan", "test scenarios", "test cases", "rencana pengujian", "skenario tes", "kasus uji".
---

# Test plan

**Iron law: every AC has at least one scenario that would fail if the AC were broken, and every scenario names the task that writes it.**

## Interface

- Reads: SPEC.md (ACs, `## Ext:` sections from earlier hooks: threat-model, privacy-review, api-contract, ui-design states), PLAN.md (tasks, `Test:` lines), existing tests and fixtures for conventions.
- Writes: `## Ext: test-plan` in PLAN.md. New tasks only after the user approves them.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-plan`, which hands off to `throughline-implement`; implement writes each task's scenarios test-first, `throughline-verify` maps evidence per scenario, and `throughline-e2e` runs the scenarios marked `e2e`.

## 1. Expand each AC

For each `AC-n`, list scenarios:

- **Happy path**: the AC as written, with realistic data.
- **Edges**: empty, one, many, the limit and one past it, unicode and long text, time zones and dates, rounding for money.
- **Errors**: invalid input, missing resource, dependency down or slow.
- **Permissions**: signed out, another user or tenant, a role without rights (from threat-model when present).
- **States** for UI: every state listed by ui-design.

Keep only scenarios that can fail differently from the others; no duplicates for coverage's sake.

## 2. Pick the level

The cheapest level that proves it: **unit** for pure logic, **integration** for handlers with their real database or HTTP layer, **e2e** only for main user flows across screens or services (at most one or two per feature). Match the repo's existing test layout and runner.

## 3. Record

```markdown
## Ext: test-plan (<date>)
| # | AC | Scenario | Level | Data | Task | File |
|---|----|----------|-------|------|------|------|
| S1 | AC-1 | admin exports this month: CSV has 3 rows, header first | integration | 3 invoices in ws-1 | T1 | tests/export.test.ts |
| S2 | AC-2 | member of ws-2 gets 404, body has no invoice data | integration | invoice in ws-1 | T2 | tests/export.test.ts |
| S3 | AC-1 | admin clicks Export and gets a file | e2e | seed: demo workspace | T3 | e2e/export.spec.ts |
Main flows for e2e: S3
Test data: <fixtures or seed to create; never production data or real personal data>
```

## 4. Gate

Every AC has a scenario and every scenario has a task → pass and hand back.

A scenario that no existing task covers needs a new task or a wider `Test:` line, which changes the approved plan: show the additions, ask the user to approve them, then end your turn. On approval add the tasks to PLAN.md and log it with the user's name.

## Red flags

Scenarios copied from the AC text with no data · e2e for what a unit test proves · test data that is a copy of production · adding tasks to an approved plan without asking · a scenario that cannot fail.
