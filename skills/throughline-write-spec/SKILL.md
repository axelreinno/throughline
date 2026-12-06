---
name: throughline-write-spec
description: Turn an idea, feature request, or bug report into an implementation-ready SPEC.md with numbered, testable acceptance criteria, through a short structured interview. Use when the user wants to build, add, or change something and there is no approved spec, or says "spec this", "write a spec/PRD", "define requirements", "buatkan spec/PRD". Works alone; feeds write-plan when installed.
---

# Write spec

**Iron law: no code in this skill. Your job ends when the user approves the spec.**

## Interface

- Reads: the request, the repo. Optional: `.throughline/config.yml`.
- Writes: `docs/throughline/<slug>/SPEC.md` (`<slug>` = short kebab-case name).
- Sets: `Status: spec-approved`.
- Next: `throughline-write-plan` if installed; otherwise tell the user the spec is ready to build from.

## 1. Scan context

Read before you ask: `README*`, `AGENTS.md` / `CLAUDE.md`, manifests (`package.json`, `pyproject.toml`, `go.mod`, `pubspec.yaml`, `build.gradle`, ...), existing `docs/throughline/` and `docs/adr/`, and the code the change touches.

Classify greenfield (stack is open) or brownfield (stack is a fact; list what the change can reuse: auth, logging, flags, queues, LLM client, design system).

Done when you can say in two lines what exists today and which stack it runs on.

## 2. Interview

Ask only what the repo and request leave open. Follow [`references/INTERVIEW.md`](references/INTERVIEW.md): rounds of ≤ 5 questions, options with one **(Recommended)**, at most 3 rounds. Use the harness's multiple-choice tool if it has one.

Record answers as `DEC-n`. "Just write it" or nobody to ask → take Recommended, record as `A-n`, continue.

Done when settled (by user, repo, or assumption): problem and who has it · measurable success · in scope / out of scope · stack items from INTERVIEW.md.

## 3. Write SPEC.md

Fill [`references/SPEC-TEMPLATE.md`](references/SPEC-TEMPLATE.md):
- Every user-visible behaviour becomes `AC-n` in Given / When / Then, checkable by a command or scripted check.
- Include failure paths: invalid input, unauthorized caller, provider/network/LLM failure, empty state.
- Name the test seam per AC: the highest level that can observe it.
- Delete sections that carry nothing. `Status: draft`.

Done when every in-scope item maps to at least one AC.

## 4. Gate: approval

Show a one-screen summary in the user's language: problem, scope, AC list, scope-shaping assumptions, open questions. Apply corrections. On approval set `Status: spec-approved`.

## Red flags

Writing code or scaffolding · an AC with "works well" / "is fast" and no number · asking what the repo already answers · more than 3 interview rounds.
