---
name: throughline-workflow
description: Optional router for the spec2ship skills (write-spec, write-plan, implement, verify, review, ship, debug). Use at the start of a feature, bugfix, or change request when several spec2ship skills are installed, when the user says "build", "add", "implement", "ship", "bikin fitur", "kerjakan", or asks which stage comes next. Reads docs/specs/*/ Status lines and loads the right stage skill.
---

# Using spec2ship

Every spec2ship skill works on its own. This router only connects the ones that are installed. Talk to the user in their language.

## Bricks

| Stage | Skill | Reads | Writes | Sets `Status:` |
|-------|-------|-------|--------|----------------|
| Spec | `write-spec` | request, repo | `SPEC.md` | `spec-approved` |
| Plan | `write-plan` | `SPEC.md` (or request) | `PLAN.md` | `plan-approved` |
| Implement | `implement` | `PLAN.md` (or request) | commits, ticked tasks | `implemented` |
| Verify | `verify` | `SPEC.md` ACs (or request) | `## Verify` | `verified` |
| Review | `review` | diff + `SPEC.md` | `## Review` | `reviewed` |
| Ship | `ship` | reviewed branch | PR, `## Ship` | `shipped` |
| Support | `debug` | a failure | root cause note | — |

All files live in `docs/specs/<slug>/`. The `Status:` line at the top of SPEC.md and PLAN.md is the shared state.

## Route

1. Find `docs/specs/*/SPEC.md` / `PLAN.md` for this work and read their `Status:`.
2. Pick the next stage from the table: no spec → `write-spec`; `spec-approved` → `write-plan`; `plan-approved` / `implementing` → `implement`; `implemented` → `verify`; `verified` → `review`; `reviewed` → `ship`; `shipped` → done.
3. If that skill is not installed, do the stage inline following its row above, or skip it with the user's consent and record the skip in PLAN.md.
4. Say the stage in one line ("Stage 3/6: implement, task 4 of 7") and load the skill.

## Sizing

- **Micro** (one-file fix): 3-line SPEC.md → implement → verify → ship. Review = self-check of the diff.
- **Standard**: every stage.
- **Large**: split into several Standard specs.

## Project config (optional)

Skills detect commands from the repo. To pin them, add to `AGENTS.md` or `CLAUDE.md`:

```markdown
## spec2ship
- Stack: <web | backend | mobile | ai-app>, <framework>
- Test: <command>
- Lint / typecheck: <command>
- Build: <command>
- Evals: <command or "none">
- Default branch: main
- PR: gh | glab | none
- Deploy: <how a merge reaches production>
- Smoke check: <URL, command, or manual step>
- Rollback: <command or procedure>
- Auto-merge allowed: no
```
