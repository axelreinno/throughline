---
name: throughline-write-plan
description: Research the codebase, then break an approved SPEC.md into small, ordered, independently testable tasks in PLAN.md. Each task is a self-contained story file (behaviour, AC, files, context to follow, test command) so it can be implemented without rereading the whole spec. Use when a SPEC.md has Status spec-approved, or the user says "plan this", "break it down", "buat task/plan". Hands off to throughline-implement.
---

# Write plan

**Iron law: research before planning, and every task names the test that proves it. No code in this skill.**

## Interface

- Reads: `docs/throughline/<slug>/SPEC.md` with `Status: spec-approved` (missing or not approved → stop and load `throughline-write-spec`); the code the spec touches; `.throughline/config.yml` (`rules:`, `adr:`, `approval:`); `Accepted` ADRs.
- Writes: `docs/throughline/<slug>/PLAN.md`; `Proposed` ADRs for triggers the spec did not foresee.
- Sets: `Status: plan-approved`.
- Next: load `throughline-implement`.
- Hooks: `after-plan` extensions run after the gate, before hand-off ([contract](../throughline-workflow/references/EXTENSIONS.md)).

## 1. Research

Map the code before slicing. For each AC, find and write down:
- the files it will change and the entry point (route, screen, command, prompt);
- the closest existing feature to copy the pattern from;
- helpers, types, and fixtures to reuse;
- the closest existing test and how it is run.

With subagent support, research independent areas in parallel and keep only their findings. Record what you found in each task's `Context` line, not in a separate essay.

Done when every AC has its files, a pattern to follow, and a test to imitate.

## 2. Slice

- **Vertical**: one task = one observable behaviour end to end, not one layer.
- **Small**: one task = one commit, roughly < 200 changed lines.
- **Risk first**: new dependency, migration, model behaviour come early.
- **Traceable**: each task lists its AC-n; each AC-n has a task. A `## Success` metric whose measurement is built in this feature (an event, a query, a dashboard) also gets a task.
- **Verifiable**: each task names its test file and the command that runs only that test. No test runner in the project (`commands.test: none`) → the first task adds one: a runner the stack ships (`node --test`, `python3 -m unittest`, `go test`, `cargo test`), or a library added with an ADR (e.g. Playwright for behaviour that needs a browser). "Check manually in the browser" is not a test, even where an older SPEC names it as the seam: behaviour that needs a browser gets a browser runner with an ADR, offered as the Recommended option. Only if the user declines is it checked by hand: log their decision with their name.
- Migrations, flags, and config come before the code that needs them.

## 3. Check rules and ADRs

Check the planned approach against `rules:` and `Accepted` ADRs. If research shows a trigger the spec missed (a dependency, a datastore, a migration that breaks, a public contract change), write a `Proposed` ADR from [`../throughline-workflow/references/ADR-TEMPLATE.md`](../throughline-workflow/references/ADR-TEMPLATE.md) and present it with the plan.

Done when no task violates a rule or an `Accepted` ADR, and every new trigger has a Proposed ADR.

## 4. Write PLAN.md

Prose in the config `language` ([language rule](../throughline-workflow/references/ARTIFACTS.md#language)). Each task is a story file: someone with only this task, SPEC.md, and the repo can do it.

```markdown
# Plan: <title>

Status: draft
Spec: ./SPEC.md
Branch: feat/<slug>          (must match git.branch from the config)

## Tasks
- [ ] T1: <behaviour> — AC-1
  - Files: src/...
  - Context: follow <file:function>; reuse <helper>; <constraint from SPEC or ADR>
  - Test: tests/... (`<command that runs only this test>`)
  - Done when: <observable result>

## Risks
- <risk> → <mitigation / task>

## Log
## Verify
## Review
## Ship
```

## 5. Gate: approval

Show tasks with AC mapping, and any new ADR, in the user's language. Apply corrections. With `approval: pr`, the plan and new ADRs go to a PR for review. On approval set `Status: plan-approved`, set new ADRs to `Accepted`, run the `after-plan` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order (a hook that asks the user ends your turn), and load `throughline-implement`.

## Red flags

Planning before reading the code · a task like "set up models" with no behaviour · a task without a test command or Context · an AC no task covers · a new dependency in a task with no ADR · code in this stage.
