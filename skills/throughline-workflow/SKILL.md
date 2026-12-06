---
name: throughline-workflow
description: Router for the throughline workflow (throughline-write-spec, throughline-write-plan, throughline-implement, throughline-verify, throughline-review, throughline-ship, throughline-debug). Loaded at session start. Use at the start of any feature, bugfix, or change request that touches code, when the user says "build", "add", "implement", "ship", "bikin fitur", "kerjakan", or asks which stage comes next. Reads docs/throughline/*/ Status lines and loads the right stage skill.
---

# Throughline workflow

Throughline is one workflow. Each stage ends on a gate and hands off to the next by loading its skill; this router decides where to start. Talk to the user in their language.

## Stages

| Stage | Skill | Reads | Writes | Sets `Status:` |
|-------|-------|-------|--------|----------------|
| Spec | `throughline-write-spec` | request, repo | `SPEC.md` | `spec-approved` |
| Plan | `throughline-write-plan` | `SPEC.md` | `PLAN.md` | `plan-approved` |
| Implement | `throughline-implement` | `PLAN.md` | commits, ticked tasks | `implemented` |
| Verify | `throughline-verify` | `SPEC.md` ACs | `## Verify` | `verified` |
| Review | `throughline-review` | diff + `SPEC.md` | `## Review` | `reviewed` |
| Ship | `throughline-ship` | reviewed branch | PR, `## Ship` | `shipped` |
| Support | `throughline-debug` | a failure | root cause note | — |

All files live in `docs/throughline/<slug>/`. The `Status:` line at the top of SPEC.md and PLAN.md is the shared state. A stage whose input is missing or not yet approved stops and routes back to the stage that produces it.

## Route

1. Find `docs/throughline/*/SPEC.md` / `PLAN.md` for this work and read their `Status:`.
2. Pick the next stage from the table: no spec → `throughline-write-spec`; `spec-approved` → `throughline-write-plan`; `plan-approved` / `implementing` → `throughline-implement`; `implemented` → `throughline-verify`; `verified` → `throughline-review`; `reviewed` → `throughline-ship`; `shipped` → done.
3. Skip a stage only when the user says so; record the skip and the reason in PLAN.md.
4. Say the stage in one line ("Stage 3/6: implement, task 4 of 7") and load the skill.

## Sizing

- **Micro** (one-file fix): write a 3-line SPEC.md (problem, change, how to verify) and a one-task PLAN.md, both approved in one message → implement → verify → ship. Review = self-check of the diff.
- **Standard**: every stage.
- **Large**: split into several Standard specs.

## Project config

Project settings live in `.throughline/config.yml`. If it is missing: detect commands from manifests and CI config, ask once for what cannot be detected, and offer to save the file.

```yaml
version: 1
language: en            # language of SPEC/PLAN/ADR documents
stack: { type: web, framework: nextjs }
commands: { test: pnpm test, lint: pnpm lint, typecheck: pnpm typecheck, build: pnpm build, evals: none }
ship: { default_branch: main, pr: gh, deploy: "auto on merge via Vercel", smoke: "curl -fsS https://example.com/health", rollback: "vercel rollback", auto_merge: false }
```
