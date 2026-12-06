---
name: throughline-write-plan
description: Break a spec or a clear request into small, ordered, independently testable tasks in PLAN.md, each mapped to an acceptance criterion with its test command. Use when a SPEC.md has Status spec-approved, or the user says "plan this", "break it down", "buat task/plan". Works alone; feeds implement when installed.
---

# Write plan

**Iron law: every task names the test that proves it. No code in this skill.**

## Interface

- Reads: `docs/throughline/<slug>/SPEC.md`. If there is none: restate the request as 3–7 numbered acceptance criteria (`AC-n`), confirm them with the user, and save them as a minimal SPEC.md with `Status: spec-approved`.
- Writes: `docs/throughline/<slug>/PLAN.md`.
- Sets: `Status: plan-approved`.
- Next: `throughline-implement` if installed; otherwise the plan is the checklist to code from.

## 1. Read

Read the spec and the code each AC touches. Find the patterns to follow: where similar endpoints/screens/prompts live, how they are tested, which helpers exist.

Done when each AC has the file(s) it changes and the closest existing test.

## 2. Slice

- **Vertical**: one task = one observable behaviour end to end, not one layer.
- **Small**: one task = one commit, roughly < 200 changed lines.
- **Risk first**: new dependency, migration, model behaviour come early.
- **Traceable**: each task lists its AC-n; each AC-n has a task.
- **Verifiable**: each task names its test file and the command that runs only that test.
- Migrations, flags, config come before code that needs them.

## 3. Write PLAN.md

```markdown
# Plan: <title>

Status: draft
Spec: ./SPEC.md
Branch: feat/<slug>

## Tasks
- [ ] T1: <behaviour> — AC-1
  - Files: src/...
  - Test: tests/... (`<command>`)

## Risks
- <risk> → <mitigation / task>

## Verify
## Review
## Ship
```

## 4. Gate: approval

Show tasks with AC mapping in the user's language. Apply corrections. On approval set `Status: plan-approved`.

## Red flags

A task like "set up models" with no behaviour · a task without a test command · an AC no task covers · code in this stage.
