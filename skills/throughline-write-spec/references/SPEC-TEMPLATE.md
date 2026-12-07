# <Title>

Status: draft
Owner: <name>
Size: Micro | Standard | Large
Stack: <web | backend | mobile | ai-app>, <framework>
ADR: <ADR-NNNN (Proposed | Accepted), or —>
Brief: <./BRIEF.md, or —>
Date: <YYYY-MM-DD>

## Problem

<Who has the problem, what happens today, why it matters now. 2–5 sentences.>

## Success

<What is measurably true after shipping. Example: "p95 search latency < 300 ms", "user can export a CSV of their invoices", "eval pass rate ≥ 90% on the support-intent set".>

## Scope

In:
- ...

Out (non-goals):
- ...

## Acceptance criteria

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given <state>, when <action>, then <observable result> | e.g. `POST /invoices/export` integration test |
| AC-2 | Given no session, when <action>, then 401 | endpoint test |

## Design

<Only what the plan needs: data model changes, API contract (method, path, request, response, errors), screens and states, prompts/tools/model for AI features, new dependencies with the reason. Prefer what the codebase already has.>

## Stack notes

<Keep the blocks that apply, delete the rest.>

- **Web**: routes/pages, loading/empty/error states, accessibility (keyboard, labels, contrast), SEO if public.
- **Backend/API**: authz check per resource, validation at the boundary, idempotency, migrations (forward + rollback), rate limits, observability (logs/metrics).
- **Mobile**: platforms + min OS, offline behaviour, permissions, deep links, store review impact, app version gating.
- **AI app**: model + fallback, prompt location, tool schemas, eval set (≥ 10 cases incl. adversarial), cost/latency budget, PII handling, prompt-injection boundary.

## Decisions and assumptions

| ID | Decision | Source |
|----|----------|--------|
| DEC-1 | ... | user, round 1 |
| A-1 | ... | assumed (Recommended option) |

## Open questions

- [ ] <question> — blocking | non-blocking
