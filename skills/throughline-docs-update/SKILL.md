---
name: throughline-docs-update
description: Throughline extension (hook, after-review, optional). Keep the project's docs in step with the change before it ships - README usage and setup, API reference, configuration and .env.example, CLI help, user guides - by finding every doc that mentions what the diff changed and updating it, or failing with the list. Runs when registered under extensions in .throughline/config.yml, or when the user asks to "update the docs", "update README", "dokumentasi", "perbarui README", "docs ketinggalan".
---

# Docs update

**Iron law: every user-facing doc that describes something the diff changed is updated on this branch, or the gap is listed; docs describe only what the code does now.**

## Interface

- Reads: `git diff <default>...HEAD`, SPEC.md (ACs, `## Ext:` sections), `README*`, `docs/` (except `docs/throughline/` and `docs/adr/`), API docs, `.env.example`, CLI help text, `CONTRIBUTING*`.
- Writes: those docs; one commit `docs: ...`; `## Ext: docs-update` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-review`, which hands off to `throughline-ship`.

## 1. List what changed for a reader

From the diff and SPEC.md: new or changed commands, endpoints, flags, config keys, env vars, defaults, setup steps, screens a guide shows, removed features. Internal refactors need nothing.

## 2. Find every mention

Search the docs for each item (`rg -n "<name>|<old name>|<flag>"`), including code samples and screenshots' captions. Note docs that should mention a new item but do not (a new env var missing from README's setup).

Done when each item has its list of docs to change, or "no doc mentions it, none needs to".

## 3. Update

- Change only what is now wrong or missing; keep each doc's voice and language. Do not rewrite unrelated sections.
- Code samples must run: copy them from a test or run them once.
- Env vars: name, purpose, example placeholder; never a real value.
- Removed or renamed items: say so where readers will look for the old name.
- Generated docs (OpenAPI renders, typedoc): regenerate with the project's command; do not hand-edit output.

Docs only: if updating a doc shows the code is wrong or unclear (a confusing flag name), do not change code here; record it as a finding for the user.

Commit: `docs: <what changed> (<slug>)`.

## 4. Record and gate

```markdown
## Ext: docs-update (<date>)
| Item | Docs updated | Note |
|------|--------------|------|
| POST /invoices | docs/api.md, README (curl sample run: 201) | |
| INVOICE_DB_PATH | README setup, .env.example | |
Commit: 3f2a1c9 docs: invoice creation and storage path
```

Pass when every item is done or justified. Fail when a doc still describes old behaviour and cannot be fixed here; list it.

## Red flags

A sample that was never run · docs for planned features · editing `docs/throughline/` or ADRs as if they were user docs · a real secret in `.env.example` · code changes slipped into a docs commit.
