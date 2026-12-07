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

<An outcome for users or the business, never "the ACs pass". Baseline is a value or TBD (with an open question); "Measured by" names the data and the query, tool, or test that reads it, which exists [code] or is built in this feature.>

| Metric | Baseline | Target | Measured by | Timeframe |
|--------|----------|--------|-------------|-----------|
| p95 search latency | 1.2 s [code] | < 300 ms [user] | `search_ms` histogram in Grafana [code] | 2 weeks after release |

## Scope

In:
- ...

Out (non-goals):
- <excluded thing> (later: <version or phase> | not planned)

## Roles and permissions

<Only when more than one role is involved. Every actor named in an AC appears here.>

| Action | <Role A> | <Role B> |
|--------|----------|----------|
| <action> | ✅ | ❌ |

## Acceptance criteria

<One observable result per AC (a status, a message, or a screen state) and at most one persisted effect; an AC with more becomes two. Every new access path has both a 401 AC (no session) and a 404 AC (caller outside the resource). More than about six ACs for one screen or endpoint, not counting its 401 and 404, means it should be split.>

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given <state>, when <action>, then <observable result> | e.g. `POST /invoices/export` integration test |
| AC-2 | Given no session, when <action>, then 401 | endpoint test |
| AC-3 | Given a caller outside the workspace, when <action>, then 404 and no data | endpoint test |

## States

<Each screen or endpoint the feature adds or changes, and what the user sees in each state; `N/A` where a state cannot occur. Delete for changes with no screen or endpoint.>

| Screen / endpoint | Loading | Empty | Error | Success |
|-------------------|---------|-------|-------|---------|
| <name> | <...> | <...> | <...> | <...> |

## Design

<Only what the plan needs: data model changes, API contract (method, path, request, response, errors), prompts/tools/model for AI features, new dependencies with the reason. Prefer what the codebase already has.>

## Stack notes

<Keep the blocks that apply, delete the rest.>

- **Web**: routes/pages, accessibility (keyboard, labels, contrast), SEO if public.
- **Backend/API**: authz check per resource, validation at the boundary, idempotency, migrations (forward + rollback), rate limits, observability (logs/metrics).
- **Mobile**: platforms + min OS, offline behaviour, permissions, deep links, store review impact, app version gating.
- **AI app**: model + fallback, prompt location, tool schemas, eval set (≥ 10 cases incl. adversarial), cost/latency budget, PII handling, prompt-injection boundary.

## Decisions and assumptions

| ID | Decision | Source | If wrong |
|----|----------|--------|----------|
| DEC-1 | ... | user, round 1 | — |
| A-1 | ... | assumed (Recommended option) | <what breaks or must change> |

## Open questions

<Blocking only when a wrong guess could expose data, lose money, or force an irreversible change (a destructive migration, a published contract). Every other question gets an `A-n` with a default and is non-blocking.>

- [ ] <question> — blocking | non-blocking
