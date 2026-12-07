---
name: throughline-write-spec
description: Turn an idea, chosen brief, or feature request into an implementation-ready SPEC.md with numbered, testable acceptance criteria, through a short structured interview, and propose an ADR when the change needs one. Use when the user wants to build, add, or change something and there is no approved spec, when a BRIEF.md has Status brief-chosen, or says "spec this", "write a spec/PRD", "define requirements", "buatkan spec/PRD". Hands off to throughline-write-plan.
---

# Write spec

**Iron law: no code in this skill. Your job ends when the user approves the spec, and any ADR it needs.**

## Interface

- Reads: the request; `docs/throughline/<slug>/BRIEF.md` when it exists; the repo; `.throughline/config.yml` (`rules:`, `adr:`, `approval:`); existing ADRs.
- Writes: `docs/throughline/<slug>/SPEC.md`; `Proposed` ADRs in `docs/adr/` (or `adr.dir`) when a trigger fires.
- Sets: `Status: spec-approved`; ADRs `Accepted` on approval.
- Next: load `throughline-write-plan`.
- Hooks: `after-spec` extensions run after the gate, before hand-off ([contract](../throughline-workflow/references/EXTENSIONS.md)).

## 1. Scan context

Read before you ask: BRIEF.md (its MVP, rejected options, and open questions are settled input; do not reopen them), `README*`, `AGENTS.md` / `CLAUDE.md`, manifests (`package.json`, `pyproject.toml`, `go.mod`, `pubspec.yaml`, `build.gradle`, ...), existing `docs/throughline/` and ADRs, and the code the change touches.

Classify greenfield (stack is open) or brownfield (stack is a fact; list what the change can reuse: auth, logging, flags, queues, LLM client, design system).

Done when you can say in two lines what exists today and which stack it runs on.

## 2. Interview

Ask only what the brief, the repo, and the request leave open. Follow [`references/INTERVIEW.md`](references/INTERVIEW.md): rounds of ≤ 5 questions, options with one **(Recommended)**, at most 3 rounds (1 when a brief exists). Use the harness's multiple-choice tool if it has one.

Record answers as `DEC-n`. "Just write it" or nobody to ask → take Recommended, record as `A-n`, continue.

Done when settled (by user, brief, repo, or assumption): problem and who has it · measurable success · in scope / out of scope · stack items from INTERVIEW.md.

## 3. Write SPEC.md

Fill [`references/SPEC-TEMPLATE.md`](references/SPEC-TEMPLATE.md), prose in the config `language` ([language rule](../throughline-workflow/references/ARTIFACTS.md#language)):
- `Owner:` is the person driving the work (ask once if unclear).
- Every user-visible behaviour becomes `AC-n` in Given / When / Then, checkable by a command or scripted check.
- Include failure paths: invalid input, unauthorized caller, provider/network/LLM failure, empty state.
- Name the test seam per AC: the highest level that can observe it.
- Check the design against `rules:` in the config and against `Accepted` ADRs. A conflict is resolved now: change the design, or propose an ADR that supersedes the old one.
- Delete sections that carry nothing. `Status: draft`.

Done when every in-scope item maps to at least one AC and no rule or ADR is violated.

## 4. Clarify

Reread the draft as the person who will implement it. Mark every place where two readings are possible (a vague quantity, an unnamed error case, an undefined term). Resolve each in one short round with the user, or record it as `A-n`. Blocking items left open go to `## Open questions`.

Done when no AC can be read two ways.

## 5. ADR check

Compare the design with the ADR triggers (config `adr.triggers`; default: dependency, datastore or service, breaking migration, public API contract, auth, infra or deploy, LLM provider or data-writing AI tool). For each trigger that fires, write an ADR from `throughline-workflow`'s [`references/ADR-TEMPLATE.md`](../throughline-workflow/references/ADR-TEMPLATE.md) with `Status: Proposed`, prose in the config `language`, and list it in SPEC.md's `ADR:` line.

Done when every fired trigger has a Proposed ADR, or the design no longer fires it.

## 6. Gate: approval

Show a one-screen summary in the user's language: problem, scope, AC list, scope-shaping assumptions, proposed ADRs with their one-line decision, open questions. Apply corrections.

- `approval: chat` (default): approval in chat.
- `approval: pr`: commit SPEC.md and the ADRs on the feature branch, open a PR for a teammate, and wait for approval there.

On approval set SPEC.md `Status: spec-approved`, set each ADR to `Accepted` with `Approved by:`, then run the `after-spec` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order before anything else. A hook that asks the user ends your turn; continue with the next hook after the answer. A failed required hook sends the spec back to step 3. Load `throughline-write-plan` only when every hook has passed or been logged.

## Red flags

Writing code or scaffolding · an AC with "works well" / "is fast" and no number · asking what the repo or brief already answers · a new dependency or datastore in the design with no ADR · more than 3 interview rounds.
